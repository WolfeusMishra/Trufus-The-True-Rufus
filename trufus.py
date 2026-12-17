"""Trufus by Wolfeus LakeHouse."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import platform
import plistlib
import shutil
import subprocess
import tempfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

FAT32_MAX = 2**32 - 1
SYSTEM_FOLDERS = {".spotlight-v100", ".trashes", ".fseventsd",
                  ".ds_store", "system volume information", "$recycle.bin"}


def command(*args):
    return subprocess.run(args, check=True, capture_output=True).stdout


def usb_identity(root):
    """Accept only the root of a mounted FAT32 USB volume."""
    system = platform.system()
    if system == "Darwin":
        info = plistlib.loads(command("diskutil", "info", "-plist", str(root)))
        valid = (info.get("MountPoint") == str(root)
                 and info.get("BusProtocol") == "USB"
                 and info.get("Internal") is False
                 and "FAT32" in info.get("FilesystemName", "").upper())
        identity = (info.get("DeviceIdentifier"), info.get("VolumeUUID"))
    elif system == "Linux":
        data = json.loads(command("lsblk", "--json", "--paths", "--output",
                                  "NAME,TRAN,FSTYPE,FSVER,MOUNTPOINTS,UUID,MAJ:MIN"))
        valid, identity = linux_volume(data["blockdevices"], str(root))
    elif system == "Windows" and root == Path(root.anchor) and root.drive[:1].isalpha() and len(root.drive) == 2:
        letter = root.drive[0]
        script = (
            f"$p = Get-Partition -DriveLetter '{letter}' -ErrorAction Stop; "
            "$d = $p | Get-Disk -ErrorAction Stop; "
            "$v = $p | Get-Volume -ErrorAction Stop; "
            "[pscustomobject]@{Bus=[string]$d.BusType; FS=[string]$v.FileSystem; "
            "Boot=$d.IsBoot; System=$d.IsSystem; ID=$v.UniqueId} | ConvertTo-Json"
        )
        info = json.loads(command("powershell.exe", "-NoProfile", "-NonInteractive",
                                  "-Command", script).decode("utf-8-sig"))
        valid = (info["Bus"] == "USB" and info["FS"] == "FAT32"
                 and not info["Boot"] and not info["System"])
        identity = (info["ID"],)
    else:
        valid, identity = False, ()
    if not valid or not all(identity) or not os.access(root, os.W_OK):
        raise ValueError("Choose the root of a writable FAT32 volume on a USB drive.")
    return identity


def linux_volume(devices, root, transport=None):
    for device in devices:
        bus = device["tran"] or transport
        if (bus == "usb" and device["fstype"] == "vfat"
                and device["fsver"] == "FAT32" and root in (device["mountpoints"] or [])):
            return True, (device["uuid"], device["maj:min"])
        valid, identity = linux_volume(device.get("children", []), root, bus)
        if valid:
            return valid, identity
    return False, ()


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.digest()


@contextmanager
def installer_source(path):
    if path.is_dir():
        yield path
        return
    if platform.system() != "Darwin" or path.suffix.casefold() != ".iso":
        raise ValueError("Select a mounted installer folder or a Windows ISO on macOS.")
    attached = plistlib.loads(command("hdiutil", "attach", "-readonly", "-nobrowse",
                                      "-plist", str(path)))
    entities = attached["system-entities"]
    device = next((item["dev-entry"] for item in entities if "dev-entry" in item), None)
    try:
        mount = next((item["mount-point"] for item in entities if "mount-point" in item), None)
        if not mount:
            raise ValueError("macOS could not mount a volume from this ISO.")
        yield Path(mount)
    finally:
        if device:
            command("hdiutil", "detach", device)


def mac_format_target(root):
    info = plistlib.loads(command("diskutil", "info", "-plist", str(root)))
    if (info.get("MountPoint") != str(root) or info.get("BusProtocol") != "USB"
            or info.get("Internal") is not False or info.get("WholeDisk") is not False
            or not info.get("DiskUUID")):
        raise ValueError("Formatting requires a mounted external USB partition with a disk UUID.")
    return info["DeviceIdentifier"], info["DiskUUID"]


def format_mac_partition(root, expected):
    if mac_format_target(root) != expected:
        raise ValueError("The selected USB partition changed before formatting.")
    command("diskutil", "eraseVolume", "MS-DOS FAT32", "TRUFUS", expected[0])
    info = plistlib.loads(command("diskutil", "info", "-plist", expected[0]))
    if info.get("DiskUUID") != expected[1] or not info.get("MountPoint"):
        raise ValueError("Could not verify the formatted USB partition.")
    return Path(info["MountPoint"])


def mac_usb_volumes():
    listing = plistlib.loads(command("diskutil", "list", "-plist", "external", "physical"))
    volumes = []
    for disk in listing["AllDisksAndPartitions"]:
        for partition in disk.get("Partitions", []):
            identifier = partition["DeviceIdentifier"]
            info = plistlib.loads(command("diskutil", "info", "-plist", identifier))
            mount = info.get("MountPoint")
            if (mount and info.get("BusProtocol") == "USB"
                    and info.get("Internal") is False
                    and info.get("WholeDisk") is False):
                label = info.get("VolumeName", identifier)
                size = info.get("TotalSize", 0) / 10**9
                volumes.append((f"{label} · {size:.1f} GB · {mount}", mount))
    return volumes


def installer_files(source):
    files = []
    names = set()
    for folder, dirs, filenames in os.walk(source, followlinks=False):
        for name in dirs + filenames:
            if (Path(folder) / name).is_symlink():
                raise ValueError("The installer source contains a symbolic link.")
        for name in filenames:
            path = Path(folder) / name
            relative = path.relative_to(source)
            key = relative.as_posix().casefold()
            if key in names or relative.parts[0].casefold() in SYSTEM_FOLDERS or not path.is_file():
                raise ValueError(f"Unsupported installer file: {relative}")
            names.add(key)
            files.append((path, relative))
    if not {"efi/boot/bootx64.efi", "sources/boot.wim"} <= names or not (
            {"sources/install.wim", "sources/install.esd", "sources/install.swm"} & names):
        raise ValueError("Choose the root of a mounted Windows x64 installer ISO.")
    return files


def write_installer(source, target, expected_identity, progress):
    if source == target or target in source.parents or source in target.parents:
        raise ValueError("Choose separate source and destination volumes.")
    files = installer_files(source)
    total = sum(path.stat().st_size for path, _ in files)
    if shutil.disk_usage(target).free <= total:
        raise ValueError("The USB does not have enough free space.")
    with tempfile.TemporaryDirectory(prefix="trufus-") as temp:
        prepared = []
        for path, relative in files:
            if path.stat().st_size <= FAT32_MAX:
                prepared.append((path, relative))
                continue
            wimlib = shutil.which("wimlib-imagex")
            if relative.as_posix().casefold() != "sources/install.wim" or not wimlib:
                raise ValueError(f"{relative} exceeds FAT32's limit. A large install.wim requires wimlib-imagex on PATH.")
            progress("Splitting install.wim…")
            command(wimlib, "split", str(path), str(Path(temp) / "install.swm"), "3800")
            parts = sorted(Path(temp).glob("install*.swm"))
            if not parts or any(part.stat().st_size > FAT32_MAX for part in parts):
                raise ValueError("The split image is incomplete or exceeds FAT32's limit.")
            prepared.extend((part, relative.parent / part.name) for part in parts)

        if len({relative.as_posix().casefold() for _, relative in prepared}) != len(prepared):
            raise ValueError("The prepared installer has conflicting filenames.")
        if usb_identity(target) != expected_identity:
            raise ValueError("The USB changed. Select it again.")
        if any(item.name.casefold() not in SYSTEM_FOLDERS for item in target.iterdir()):
            raise ValueError("The USB must be empty. No existing files were overwritten.")
        for index, (path, relative) in enumerate(prepared, 1):
            progress(f"Copying and verifying {index}/{len(prepared)} · {relative}")
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            with path.open("rb") as source_file, destination.open("xb") as output_file:
                shutil.copyfileobj(source_file, output_file, 1024 * 1024)
                output_file.flush()
                os.fsync(output_file.fileno())
            if digest(path) != digest(destination):
                raise IOError(f"Verification failed for {relative}.")


def main():
    window = tk.Tk()
    window.title("Trufus")
    window.minsize(650, 275)
    frame = ttk.Frame(window, padding=24)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(0, weight=1)
    ttk.Label(frame, text="Trufus", font=("TkDefaultFont", 24, "bold")).grid(sticky="w")
    ttk.Label(frame, text="Windows x64 UEFI installer · Wolfeus LakeHouse").grid(sticky="w", pady=(0, 18))
    source, target = tk.StringVar(), tk.StringVar()
    status = tk.StringVar(value="Choose a Windows installer and an empty FAT32 USB volume.")
    controls = []

    def choose(variable):
        if variable is source and platform.system() == "Darwin":
            selected = filedialog.askopenfilename(filetypes=[("ISO images", "*.iso")])
            if selected:
                variable.set(selected)
            return
        if variable is target and platform.system() == "Darwin":
            try:
                volumes = mac_usb_volumes()
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                messagebox.showerror("USB discovery failed", str(exc))
                return
            if not volumes:
                messagebox.showinfo("Trufus", "Connect a mounted external USB partition.")
                return
            picker = tk.Toplevel(window)
            picker.title("Choose USB volume")
            picker.transient(window)
            for label, mount in volumes:
                def select(path=mount):
                    variable.set(path)
                    picker.destroy()
                ttk.Button(picker, text=label, command=select).pack(fill="x", padx=10, pady=4)
            picker.grab_set()
            return
        selected = filedialog.askdirectory(mustexist=True)
        if selected:
            variable.set(selected)

    for row, (variable, label) in enumerate(((source, "Choose ISO" if platform.system() == "Darwin" else "Mounted ISO"), (target, "USB volume")), 2):
        entry = ttk.Entry(frame, textvariable=variable)
        entry.grid(row=row, column=0, sticky="ew", pady=4)
        button = ttk.Button(frame, text=label, command=lambda value=variable: choose(value))
        button.grid(row=row, column=1, padx=(8, 0))
        controls.extend((entry, button))

    erase = tk.BooleanVar()
    if platform.system() == "Darwin":
        erase_box = ttk.Checkbutton(frame, text="Erase selected USB partition as FAT32", variable=erase)
        erase_box.grid(row=4, column=0, sticky="w")
        controls.append(erase_box)
    busy = False

    def finish(result):
        nonlocal busy
        busy = False
        status.set(result)
        for control in controls:
            control.configure(state="normal")

    def start():
        nonlocal busy
        try:
            if not source.get() or not target.get():
                raise ValueError("Select both the installer and the USB volume.")
            src, dst = (Path(value.get()).resolve(strict=True) for value in (source, target))
            if src == dst or dst in src.parents or src in dst.parents:
                raise ValueError("Choose separate source and destination volumes.")
            format_requested = erase.get()
            identity = mac_format_target(dst) if format_requested else usb_identity(dst)
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            messagebox.showerror("Trufus", str(exc))
            return
        action = ("Erase all files on this USB partition and create an installer?"
                  if format_requested else "Write installer files to this USB volume?")
        if not messagebox.askokcancel("Confirm destination", f"{action}\n\n{dst}"):
            return
        busy = True
        for control in controls:
            control.configure(state="disabled")

        def run():
            try:
                destination, volume_identity = dst, identity
                with installer_source(src) as mounted:
                    if format_requested:
                        files = installer_files(mounted)
                        oversized = [relative.as_posix().casefold() for path, relative in files
                                     if path.stat().st_size > FAT32_MAX]
                        if oversized and (oversized != ["sources/install.wim"]
                                          or not shutil.which("wimlib-imagex")):
                            raise ValueError("This installer needs wimlib-imagex before the USB can be prepared.")
                        required = sum(path.stat().st_size for path, _ in files)
                        info = plistlib.loads(command("diskutil", "info", "-plist", identity[0]))
                        if required >= info.get("TotalSize", 0):
                            raise ValueError("The installer is too large for the selected partition.")
                        destination = format_mac_partition(dst, identity)
                        volume_identity = usb_identity(destination)
                    write_installer(mounted, destination, volume_identity,
                                    lambda msg: window.after(0, status.set, msg))
                result = "Files verified. Eject the USB and test it on a UEFI PC."
                if platform.system() == "Darwin":
                    if usb_identity(destination) != volume_identity:
                        result = "Files verified. The USB changed before eject."
                    else:
                        try:
                            command("diskutil", "eject", volume_identity[0])
                        except (OSError, subprocess.SubprocessError):
                            result = "Files verified. Eject the USB manually."
                        else:
                            result = "Files verified and USB ejected. Test it on a UEFI PC."
            except Exception as exc:
                result = f"Stopped: {exc}. Check the USB for incomplete files before retrying."
            window.after(0, finish, result)

        threading.Thread(target=run, daemon=True).start()

    build = ttk.Button(frame, text="Create installer", command=start)
    build.grid(row=4, column=1, sticky="e", pady=12)
    controls.append(build)
    ttk.Label(frame, textvariable=status, wraplength=590).grid(row=5, columnspan=2, sticky="w")
    window.protocol("WM_DELETE_WINDOW", lambda: None if busy else window.destroy())
    window.mainloop()


if __name__ == "__main__":
    main()

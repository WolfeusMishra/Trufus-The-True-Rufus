# Trufus

Trufus by Wolfeus LakeHouse creates a Windows x64 UEFI installer on an empty, already-formatted FAT32 USB volume. This source prototype includes destination validation and SHA-256 read-back checks. It does not format drives.

## Run from source

Use Python 3.9 or newer with Tkinter. On macOS, use a Python distribution with Tk support. On Windows, use Python with the Tcl/Tk feature and run `py trufus.py`. On Ubuntu-based Linux, install your distribution's `python3-tk` package. Run `python3 trufus.py` on macOS or Linux.

## Create a USB installer

1. Mount a Windows x64 installer ISO using your operating system. Use the root of the mounted image in Trufus.
2. Prepare an empty FAT32 partition on a USB drive with your OS disk utility. Formatting erases the selected volume.
3. Select the mounted USB volume in Trufus and confirm the destination.
4. After verification completes, eject the drive and boot it on an x64 UEFI PC.

A large `sources/install.wim` requires `wimlib-imagex` on PATH. If a write stops partway through, the USB can contain incomplete files. Clear the incomplete installer files before retrying.

The prototype expects an official Windows x64 installer layout. Direct ISO input, Linux and raw disk images, Legacy BIOS, downloadable app bundles, and physical boot validation are pending. Windows and Ubuntu host support still needs hands-on testing.

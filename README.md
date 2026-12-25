# Trufus - The True Rufus

**Free to use · Proprietary software.** You may use the app and its authorized releases at no charge. All rights to the original code and project materials are reserved. See the [license](LICENSE).

## Development progress

`████████░░░░░░░░░░░░` **40%** · 12 of 30 checklist items complete

Progress counts each item in the [project roadmap](ROADMAP.md) equally.

## Download the desktop prerelease

[Trufus v0.1.0-preview.5 on GitHub](https://github.com/WolfeusMishra/Trufus-The-True-Rufus/releases/tag/v0.1.0-preview.5)

| Platform | Download |
| --- | --- |
| Windows x64 | [Portable executable](https://github.com/WolfeusMishra/Trufus-The-True-Rufus/releases/download/v0.1.0-preview.5/Trufus-Windows-x64.exe) |
| macOS Apple silicon | [App bundle ZIP](https://github.com/WolfeusMishra/Trufus-The-True-Rufus/releases/download/v0.1.0-preview.5/Trufus-macOS-arm64.zip) |
| macOS Intel | [App bundle ZIP](https://github.com/WolfeusMishra/Trufus-The-True-Rufus/releases/download/v0.1.0-preview.5/Trufus-macOS-x64.zip) |

[Windows and Intel Mac checksums](https://github.com/WolfeusMishra/Trufus-The-True-Rufus/releases/download/v0.1.0-preview.5/SHA256SUMS.txt) · [Apple silicon checksum](https://github.com/WolfeusMishra/Trufus-The-True-Rufus/releases/download/v0.1.0-preview.5/SHA256SUMS-macOS-arm64.txt)

On Windows, run the executable. On macOS, extract the ZIP and open Trufus.app. On macOS, choose an ISO directly and optionally format the selected USB partition as FAT32. On Windows, use a mounted Windows x64 ISO and an empty, preformatted FAT32 USB. An oversized `install.wim` requires `wimlib-imagex` on PATH. The builds lack publisher signing and Apple notarization.

Trufus by Wolfeus LakeHouse creates a Windows x64 UEFI installer on an empty, already-formatted FAT32 USB volume. This source prototype includes destination validation and SHA-256 read-back checks. On macOS, the optional format action erases the selected external USB partition.

## Run from source

Use Python 3.9 or newer with Tkinter. On macOS, use a Python distribution with Tk support. On Windows, use Python with the Tcl/Tk feature and run `py trufus.py`. On Ubuntu-based Linux, install your distribution's `python3-tk` package. Run `python3 trufus.py` on macOS or Linux.

## Create a USB installer

1. Mount a Windows x64 installer ISO using your operating system. Use the root of the mounted image in Trufus.
2. Prepare an empty FAT32 partition on a USB drive with your OS disk utility. Formatting erases the selected volume.
3. Select the mounted USB volume in Trufus and confirm the destination.
4. After verification completes, eject the drive and boot it on an x64 UEFI PC.

A large `sources/install.wim` requires `wimlib-imagex` on PATH. If a write stops partway through, the USB can contain incomplete files. Clear the incomplete installer files before retrying.

The prototype expects an official Windows x64 installer layout. Direct ISO input, Linux and raw disk images, Legacy BIOS, downloadable app bundles, and physical boot validation are pending. Windows and Ubuntu host support still needs hands-on testing.

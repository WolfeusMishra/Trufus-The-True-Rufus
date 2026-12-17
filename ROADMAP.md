# Trufus - The True Rufus

Wolfeus LakeHouse

## Prototype baseline

- [x] Publish the source prototype and setup guide on GitHub.
- [x] Copy a mounted Windows installer to a preformatted FAT32 USB and verify files by reading them back.
- [x] Pass fixture checks for rejecting nonempty and changed destinations.
- [x] Split and verify an oversized synthetic WIM on a virtual FAT32 disk in GitHub Actions.
- [x] Split and verify the oversized `install.wim` from Microsoft's Windows 11 Enterprise evaluation ISO on a virtual FAT32 disk. [GitHub Actions evidence](https://github.com/WolfeusMishra/Trufus-The-True-Rufus/actions/runs/50148307353) The original run verified the split image before failing during cleanup. The cleanup fix was committed separately.

## First milestone · Windows 11 USB from macOS

- [x] Implement direct, read-only ISO mounting on macOS and detach when the write finishes or raises an error.
- [x] Verify read-only ISO mounting and detach on success and error using a [GitHub-hosted Mac](https://github.com/WolfeusMishra/Trufus-The-True-Rufus/actions/runs/50150673394).
- [ ] Verify cancellation during copy.
- [x] Implement a macOS picker for mounted external FAT32 USB volumes with names and capacities.
- [ ] Validate USB discovery and eject on separate macOS test hardware.
- [x] Implement opt-in FAT32 formatting with erasure confirmation and an immediate USB partition identity recheck.
- [ ] Verify formatting on a real USB using separate test hardware.
- [ ] Format, copy, verify, and eject. Test cancellation, disconnects, and insufficient space.
- [x] Publish downloadable macOS app bundles for Intel and Apple silicon with Python and Tkinter included.
- [ ] Bundle wimlib for oversized Windows installer images. The preview requires wimlib-imagex on PATH.
- [ ] **Pass when** a physical x64 UEFI PC boots from the USB and Windows Setup reads the installation image, including a split WIM.

## Second milestone · Windows and Ubuntu hosts

- [ ] Implement and test drive preparation, permissions, and eject behavior on each host.
- [x] Publish a portable Windows x64 executable.
- [ ] Package an Ubuntu build and document supported Windows and Ubuntu versions.
- [ ] **Pass when** each supported host creates a USB that passes the same Windows Setup boot test.

## Third milestone · More images and boot modes

- [ ] Add verified raw writing for supported disk images and hybrid Linux ISOs.
- [ ] Offer UEFI and Legacy BIOS where supported by the selected image.
- [ ] Add HTTPS ISO downloads and verify against a supplied checksum when available.
- [ ] Document tested host, image, firmware, and target architecture combinations.
- [ ] **Pass when** supported Windows and Linux media boot on physical machines, including a documented Legacy BIOS case.

## Public release

- [x] Publish the [first versioned desktop prerelease](https://github.com/WolfeusMishra/Trufus-The-True-Rufus/releases/tag/v0.1.0-preview.4) with Windows and macOS downloads and SHA-256 checksums.
- [ ] Select an open-source license.
- [ ] Sign the release builds and submit the macOS app for notarization.
- [ ] Document known limitations and installation steps.
- [ ] **Pass when** someone can follow the README on each supported host and produce a bootable USB without developer tools.

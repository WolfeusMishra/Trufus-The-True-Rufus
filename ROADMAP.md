# Trufus - The True Rufus

Wolfeus LakeHouse

## Prototype baseline

- [x] Publish the source prototype and setup guide on GitHub.
- [x] Copy a mounted Windows installer to a preformatted FAT32 USB and verify files by reading them back.
- [x] Pass fixture checks for rejecting nonempty and changed destinations.
- [x] Split and verify an oversized synthetic WIM on a virtual FAT32 disk in GitHub Actions.
- [ ] Exercise the large install.wim split path with an official Windows 11 ISO.

## First milestone · Windows 11 USB from macOS

- [ ] Open a local ISO directly and clean up the mount after success, cancellation, or failure.
- [ ] Show eligible USB drives by name and capacity. Exclude internal and system disks.
- [ ] Confirm erasure and recheck the drive identity immediately before formatting.
- [ ] Format, copy, verify, and eject. Test cancellation, disconnects, and insufficient space.
- [ ] Package a macOS build with its runtime dependencies.
- [ ] **Pass when** a physical x64 UEFI PC boots from the USB and Windows Setup reads the installation image, including a split WIM.

## Second milestone · Windows and Ubuntu hosts

- [ ] Implement and test drive preparation, permissions, and eject behavior on each host.
- [ ] Package runnable Windows and Ubuntu builds and document supported versions.
- [ ] **Pass when** each supported host creates a USB that passes the same Windows Setup boot test.

## Third milestone · More images and boot modes

- [ ] Add verified raw writing for supported disk images and hybrid Linux ISOs.
- [ ] Offer UEFI and Legacy BIOS where supported by the selected image.
- [ ] Add HTTPS ISO downloads and verify against a supplied checksum when available.
- [ ] Document tested host, image, firmware, and target architecture combinations.
- [ ] **Pass when** supported Windows and Linux media boot on physical machines, including a documented Legacy BIOS case.

## Public release

- [ ] Select an open-source license and publish versioned GitHub downloads with checksums.
- [ ] Document known limitations and installation steps.
- [ ] **Pass when** someone can follow the README on each supported host and produce a bootable USB without developer tools.

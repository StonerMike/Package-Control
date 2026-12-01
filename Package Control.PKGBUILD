# Maintainer: Stoner Mike djstonerriddim@gmail.com
pkgname=package-control
pkgver=1.0.0
pkgrel=1
pkgdesc="Custom Python application for package control"
arch=('x86_64')
url="https://github.com"
license=('MIT')
depends=('python' 'glibc' 'zlib') # Add any system libraries your GUI toolkit needs (e.g., gtk3, qt6-base)
makedepends=('pyinstaller' 'python-pip') # Add python-setuptools or other build deps if needed
source=("$pkgname-$pkgver.tar.gz::https://github.com/archive/refs/tags/v$pkgver.tar.gz")
sha256sums=('SKIP') # Replace 'SKIP' with actual checksum using 'updpkgsums' before publishing

build() {
    cd "$srcdir/$pkgname-$pkgver"
    
    # Run PyInstaller CLI to create a standalone executable
    pyinstaller --onefile --windowed --name "$pkgname" package_control.py
}

package() {
    cd "$srcdir/$pkgname-$pkgver"

    # Install the compiled binary to /usr/bin/
    install -Dm755 "dist/$pkgname" "$pkgdir/usr/bin/$pkgname"

    # Install the .desktop file so it appears in Garuda's application menu
    install -Dm644 "package-control.desktop" "$pkgdir/usr/share/applications/package-control.desktop"

    # Optional: Install an icon if you have one
    # install -Dm644 "icon.png" "$pkgdir/usr/share/icons/hicolor/256x256/apps/$pkgname.png"
}

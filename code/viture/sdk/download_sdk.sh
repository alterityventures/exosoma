#!/bin/bash
# Download the VITURE XR Glasses SDK for macOS arm64 (signed link from request email, expires ~2026-10)
set -e
cd "$HOME/exosoma/code/viture/sdk"
URL='https://sys.viture.com/sdk/macos/VITURE_XR_Glasses_SDK_for_MacOS_arm64.zip?Expires=1790552033&Signature=2UDlVb6jYdwqOlINNf8wA-2Z2HBMnL9QYVB3VuDchqM67Hz7Se5HMxZs-PqFY~YSiSwhZ2osJKyBE0qau3ukKRLC5KaXhI~II2fmDLZ6GGOSiTfdWvAITz2PaVVCAbHBurXJ80BhBAUBQ8kiyKWI4l2~DsIPselpzVdv7vlWjZXkXrA2q2Kq8sW4r-QAeL4DrRN3bOI6bCs0Zhwc9RKwJbWQwBbTyEBbN0~Td7anIZOLtaDVNORYUG1Bu~YETu3~87fr251K3G2TVRT9X9Eiu05syM3Jt0nNVEsr6Gs31xUh3EzaesN2hqtyi6XOgYnTW~y1hqHMV3Ia3b~rOV0N6A__&Key-Pair-Id=K3U0YTUAANM5G8'
curl -sfL "$URL" -o viture_sdk_macos.zip
ls -la viture_sdk_macos.zip
file viture_sdk_macos.zip
unzip -oq viture_sdk_macos.zip -d macos
echo "=== unzipped ==="
find macos -maxdepth 3 | head -40
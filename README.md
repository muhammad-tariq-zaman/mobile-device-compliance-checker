# mobile-device-compliance-checker

Check MDM-enrolled phones and tablets from a CSV: devices that are not enrolled, are jailbroken or rooted, are not encrypted, or run an OS below the minimum (iOS 17.0, Android 14) are NON-COMPLIANT, worst first.

Sample input is included (sample-devices.csv).

## How to run

```sh
python3 main.py sample-devices.csv
```

## Example output

```
Mobile device compliance: 8 devices
MD-002 sara.khan (iOS 16.7): NON-COMPLIANT - outdated OS, minimum is iOS 17.0
MD-004 hina.raza (Android 13): NON-COMPLIANT - outdated OS, minimum is Android 14
MD-005 bilal.hussain (iOS 17.1): NON-COMPLIANT - device is not encrypted
MD-006 fatima.zahra (Android 14): NON-COMPLIANT - device is jailbroken or rooted
MD-007 ayesha.noor (iOS 17.4): NON-COMPLIANT - device is not enrolled in MDM
MD-001 ali.ahmed (iOS 17.2): COMPLIANT - enrolled, encrypted, OS up to date
MD-003 usman.tariq (Android 14): COMPLIANT - enrolled, encrypted, OS up to date
MD-008 usman.ali (Android 14): COMPLIANT - enrolled, encrypted, OS up to date
3 compliant, 5 non-compliant.
```

Standard library only. Run the tests with `python3 -m unittest discover`.

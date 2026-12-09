---
id: index
title: Monitor Switcher documentation
slug: /
sidebar_position: 0
---

Monitor Switcher is a Windows desktop application that switches display inputs based on USB device connection events.

## End-to-end walkthrough

Follow these steps to check your setup, add a USB device, create an automation, and confirm its activity.

### 1. Check My Devices

Open **My Devices** to review the detected displays and configured USB devices. Confirm that the displays and inputs you plan to automate are available.

![My Devices page](/e2e/my-devices.png)

### 2. Add a device

Open **Find My Device**. In **All Devices**, choose a connected, unconfigured device from the list. Alternatively, use **Detect New Device**: disconnect the device if it is already connected, select **Start Detecting**, then connect it. Add the detected device and give it a nickname so it is easy to identify in automations.

![Find My Device detection](/e2e/find-device-detection.png)

### 3. Create and use an automation

In **Automations**, select **Add automation**. Give the automation a name, keep its status enabled, choose whether it runs when a device connects or disconnects, and select the device to watch. Add one or more actions by choosing a display and its target input, then save.

The automation cards show the configured trigger and display actions. The editor screenshot shows where to set them up.

![Automation list](/e2e/automations.png)

![New automation editor](/e2e/automation-editor.png)

To use the automation, make sure USB device monitoring is enabled in **Settings**, then connect or disconnect the watched device to match its trigger. Choose the intended display inputs before testing: a triggered automation can switch real monitors.

### 4. Review Activity

Open **Activity** to review device events and automation actions, including their timestamps and success or failure status. The summary shows event totals, and the controls at the bottom let you move between pages. After testing an automation, check here for its trigger and resulting actions.

![Activity page](/e2e/activity.png)

### 5. Review Settings

**Settings** includes the application theme, activity-history range and logging controls, plus USB monitoring and its polling interval. Keep USB monitoring enabled while you want device events to trigger automations. The screenshot shows the settings layout; its monitoring control is off in this demo profile.

![Settings page](/e2e/settings.png)

## Documentation areas

- [Technical implementation](technical-implementation.md)
- [Road Map](road-map.md)

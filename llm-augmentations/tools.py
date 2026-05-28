from langchain.tools import tool


@tool
def get_password_reset_steps() -> str:
    """Get steps to reset a password"""
    return (
        "Go to Settings > Security > Reset Password. "
        "Enter your email and follow the link sent to you."
    )


@tool
def get_wifi_fix_steps() -> str:
    """Get steps to fix wifi connection issues"""
    return (
        "1. Restart your router. 2. Forget the network and reconnect. "
        "3. Check if other devices can connect."
    )


@tool
def get_battery_fix_steps() -> str:
    """Get steps to fix battery draining fast"""
    return (
        "1. Lower screen brightness. 2. Close background apps. "
        "3. Disable location services. 4. Turn off bluetooth when not needed."
    )


@tool
def get_slow_computer_fix() -> str:
    """Get steps to fix a slow computer"""
    return (
        "1. Clear temp files. 2. Uninstall unused apps. 3. Run disk cleanup."
        " 4. Check for malware. 5. Add more RAM if needed."
    )


@tool
def get_blue_screen_fix() -> str:
    """Get steps to fix blue screen of death"""
    return (
        "1. Update all drivers. 2. Run Windows memory diagnostic. "
        "3. Check for Windows updates. 4. Scan for malware."
    )


@tool
def get_no_sound_fix() -> str:
    """Get steps to fix no sound on computer"""
    return (
        "1. Check volume is not muted. 2. Update audio drivers. "
        "3. Check default playback device. 4. Restart audio service."
    )


@tool
def get_printer_fix() -> str:
    """Get steps to fix printer not working"""
    return (
        "1. Check printer is on and connected. 2. Clear print queue. "
        "3. Reinstall printer drivers. 4. Restart print spooler service."
    )


tools = [
    get_password_reset_steps,
    get_wifi_fix_steps,
    get_battery_fix_steps,
    get_slow_computer_fix,
    get_blue_screen_fix,
    get_no_sound_fix,
    get_printer_fix,
]

tools_by_name = {tool.name: tool for tool in tools}

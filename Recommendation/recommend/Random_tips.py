import random

ENERGY_SAVING_TIPS = [
    "Switch off lights and fans when leaving an empty room.",
    "Use natural daylight instead of artificial lighting whenever possible.",
    "Unplug chargers and electronic devices when they are not in use.",
    "Avoid leaving televisions, computers and other appliances on standby.",
    "Run washing machines only when you have a sufficiently full load.",
    "Avoid opening the refrigerator door unnecessarily.",
    "Keep air conditioner temperatures at a moderate level.",
    "Clean air conditioner filters regularly.",
    "Use LED bulbs instead of traditional incandescent bulbs.",
    "Avoid running high-power appliances simultaneously when unnecessary.",
    "Switch off appliances completely instead of leaving them on standby.",
    "Keep refrigerators away from direct sunlight and heat sources.",
    "Switch off electric geysers after use.",
    "Use energy-efficient appliances whenever possible.",
    "Keep doors and windows closed while using air conditioning.",
    "Avoid unnecessary use of electric heaters during mild weather.",
    "Turn off computer monitors when they are not required."
]


def get_random_tips(count=3):
    count = max(0, min(count, len(ENERGY_SAVING_TIPS)))
    return random.sample(ENERGY_SAVING_TIPS, count)


'''def display_random_tips(count=3):

    tips = get_random_tips(count)

    print("\n========== RANDOM ENERGY SAVING TIPS ==========\n")

    for i, tip in enumerate(tips, start=1):
        print(f"{i}. {tip}\n")


if __name__ == "__main__":
    display_random_tips()
'''
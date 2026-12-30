#!/usr/bin/env python
# https://github.com/ElectricViper514/Dungeon_Crawl

'''This is my first portfolio project from Codecademy. I am going to create a very simple text based
dungeon crawl where the player will be able to select their name. They will start with a small back
story and then they will be able to explore, encounter enemies, fight, flee, heal, and shop. There
will be a simple inventory management system.
A more detailed outline can be found within README.py'''

__author__      = "John W. Davis"
__copyright__   = "2024 - The Codecademy Project"
__credits__     = ["John W. Davis"]
__license__     = ""
__version__     = "0.5.0"
__maintainer__  = "John W. Davis"
__website__     = "www.VipersByteSolutions.com"
__email__       = "ElectricViper@VipersByteSolutions.com"
__status__      = "Prototype" #"Development" | "Production"


# To Do List:
# Fill out room descriptions and increase the number of rooms from 10 to 20 or more.
# Add a shop function to purchase upgraded weapons, armors, and potions
# Add additional loot
# Setup mobs with a gold range variable. Perhaps just take advantage of the dice roller already build. Giant_Rat (1d4 - 1), Goblin (1d6), Kobold (2d4 + 1) for example
# Add variations to the mobs
# Add scaling difficulty of mobs. For example levels 1 to 3 they would only get Rats, Goblins, Kobolds at levels 4 to 6 they would get very few if any Rats, Goblins, Kobolds, and start adding in Orcs, and other more difficult mobs, etc
# Add a way to add and subtract potions as they are used. Keep track of potion types or just have the option for the player to purchase a potion upgrade that would increase the healing amount of all potions and only have one "generic" potion that can have it's potency increased at the shop
# More thoughts and features to be added at a later date if I decide to pick this one back up


import os
import random
import time
from pathlib import Path

TERMS = 'This software is provided "as is", without warranties of any kind. Bugs or\nunfinished features may cause unexpected behavior, crashes or lost progress.\n\nBy installing or using this software, you acknowledge these risks and agree\nto use it at your own discretion. Nothing in this agreement limits your\nstatutory rights under applicable law.'


def accept_disclaimer():
    root = os.environ.get("LOCALAPPDATA") or os.environ.get("HOME") or os.environ.get("USERPROFILE")
    marker = Path(root) / ".vbs-games" / "DungeonCrawl" / "accepted.txt" if root else None
    try:
        if marker and marker.read_bytes() == TERMS.encode("utf-8"):
            return True
    except OSError:
        pass

    print("Dungeon Crawl | Software Disclaimer and User Agreement\n")
    print(TERMS)
    try:
        if input("\n[I] I agree    [D] Decline (default) > ").strip().lower() not in ("i", "i agree"):
            return False
        remember = input("Don't show this again? [y/N] > ").strip().lower() in ("y", "yes")
    except EOFError:
        return False
    if remember:
        try:
            if marker:
                marker.parent.mkdir(parents=True, exist_ok=True)
                marker.write_bytes(TERMS.encode("utf-8"))
            else:
                print("No user profile available. You will be asked again.")
        except OSError:
            print("Could not save your choice. You will be asked again.")
    return True


if not accept_disclaimer():
    raise SystemExit("Game cancelled.")


os.system('cls' if os.name == 'nt' else 'clear')

os.system('color')
# These are the variables to change the text color, bold, invert, and end the previous scenarios
text_bold = '\033[1m'
text_underline = '\033[4m'
text_invert = '\33[7m'
text_color_purple = '\033[95m'
text_color_blue = '\033[94m'
text_color_cyan = '\033[96m'
text_color_green = '\033[92m'
text_color_orange = '\033[93m'
text_color_red = '\033[91m'
text_end = '\033[0m'



# These are the initializing variables.
strength_bonus = 0
dexterity_bonus = 0
constitution_bonus = 0
player_attack_bonus = 1
player_defense = 10
hit_points = 10
hit_points_max = 10
player_remaining_stat_points = 10
player_stat_points_added = 0
player_stat_choice = ""
update_strength = 0
update_dexterity = 0
update_constitution = 0
continue_to_next_section = ""
dict_level_experience = {}
level = 1
level_max = 31 #Non inclusive always add 1 to the max level that you are wanting so that it will iterate through the proper levels and exp values in the dictionary.
xp_to_level = 0
monster_in_room = False
player_choice = ""
room_details = []
room_description_choice = ""



# These are the dictionaries containing initial information of player characteristics along with the stats for weapons, armor, potions, monsters, etc...

# Starting basic player stats.
dict_player_stats = {"name": "Soandso", "gender": "Genderless", "race": "Human", "strength": 10, "strength_bonus": strength_bonus, "dexterity": 10, "dexterity_bonus": dexterity_bonus, "constitution": 10, "constitution_bonus": constitution_bonus, "player_defense_rating": player_defense, "player_attack_bonus": player_attack_bonus, "level": 1, "experience": 0, "hit_points": hit_points, "hit_points_max": hit_points_max, "is_alive": True}

# Stats and their bonuses
dict_stat_bonues = {2: -4, 3: -4, 4: -3, 5: -3, 6: -2, 7: -2, 8: -1, 9: -1, 10: 0, 11: 0, 12: 1, 13: 1, 14: 2, 15: 2, 16: 3, 17: 3, 18: 4, 19: 4, 20: 5, 21: 5, 22: 6, 23: 6, 24: 7, 25: 7, 26: 8, 27: 8, 28: 9, 29: 9, 30: 10}

# Player Attack Bonus "Level": "player_attack_bonus" 
dict_player_attack_bonus = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 4, 8: 4, 9: 5, 10: 5, 11: 6, 12: 6, 13: 7, 14: 7, 15: 8, 16: 8, 17: 9, 18: 9, 19: 10, 20: 10, 21: 11, 22: 11, 23: 12, 24: 12, 25: 13, 26: 13, 27: 14, 28: 14, 29: 15, 30: 15}

# Player Level: Experience "For example once they reach 200 EXP they will ascend to level 2. At 443 EXP they will ascend to level 3."
dict_level_experience = {1: 200, 2: 443, 3: 706, 4: 983, 5: 1270, 6: 1566, 7: 1870, 8: 2180, 9: 2497, 10: 2818, 11: 3145, 12: 3476, 13: 3811, 14: 4150, 15: 4493, 16: 4839, 17: 5188, 18: 5541, 19: 5896, 20: 6254, 21: 6615, 22: 6979, 23: 7345, 24: 7713, 25: 8084, 26: 8457, 27: 8832, 28: 9209, 29: 9589, 30: 9970}

# I am currently using a sliding scale of 1.15. I useed the script below to calculate how much EXP would be needed to progress from one level to the next level.
'''
while level < (level_max):
    xp_to_level = (100 * level) ** 1.15
    exp = round(xp_to_level)
    #print(f"Level {level}: XP needed to the next level is '{exp}'.")
    dict_level_experience[level] = exp
    level += 1 

for key, value in dict_level_experience.items():
    print(f"{key}: {value}")
'''
# Player's Equipment List
dict_player_equipment = {"weapon_melee": "rusty kitchen knife","weapon_ranged": "rusty throwing knife", "armor": "rags", "gold": 0, "items": ["a small pebble", "rope belt", "a flagon of ale", {"Healing Draught": 3}]}

# The menus are not in play yet.
# Players Menu
dict_menu_main = {"W": "Move forward", "A": "Go left", "S": "Turn back", "D": "Go right", "C": "Character sheet", "I": "Inventory", "Q": "Quaff a Potion", "L": "Look Around"}

# The menus are not in play yet.
# Player Monster Encounter 
dict_menu_fight = {"A": "Melee - Attack", "B": "Ranged - Attack", "Q": "Quaff Potion", "F": "Flee"}

# "Weapon name": [Number of Damage Dice (example: 1, 4, 7), Damage Damage Dice Type (example: d4, d8, d20), Cost, type of attack "melee" or "ranged"]
dict_weapons_melee = {"rusty kitchen knife": [1, 4, 1, "melee"], "shortsword": [1, 6, 10, "melee"], "longsword": [1, 8, 20, "melee"], "greatsword": [2, 6, 50, "melee"]}

# "Weapon name": Number of Damage Dice, Value of Damage Damage, Cost, type of attack "melee" or "ranged"
dict_weapons_ranged = {"rusty throwing knife": [1, 3, 1, "ranged"], "shortbow": [1, 6, 10, "ranged"], "songbow": [1, 8, 20, "ranged"], "heavy crossbow": [2, 6, 50, "ranged"]}

# This is not in play yet.
# "Bonus Damage: -5 through +5"
dict_damage_modifier = {"Crippling": -5, "Debilitating": -4, "Weakening": -3, "Hampering": -2, "Slight Impairment": -1, "Normal": 0, "Slight Enhancement": 1, "Boosting": 2, "Strengthening": 3, "Empowering": 4, "Potent": 5}

# "Armor name": [Defence value, cost]
dict_armors = {"rags": [1, 0], "cloth armor": [2, 10], "leather armor": [3, 25], "chainmail": [6, 70], "platemail": [ 8, 200]}

# Change the potions to heal a random dice amount instead of a static amount
# Currently the potions just restore 2d4 + con bonus
# Possibly set it up to have it so there is only one type of "potion" but you can purchase upgrades to increase the healing amount by adding additional dice to the roll. 2d4, 4d4, 3d8, etc...
# "Healing potion name": [Healing value, cost].
dict_potions = {"healing draught": [30, 15], "healing elixir": [60, 40], "healing infustion": [120, 100], "healing tincture": [300, 250]}

# I intend on adding a multitude of other mobs and set it up so after the player reaches certain level thresholds to have more difficult mobs to start to appear while lesser difficult mobs slowly make fewer and fewer appearances
# {0 - name: xyz, 1 - hit_points = 5, 2 - to_hit = 1, 3 - damage = 3, 4 - defence_rating = 4, 5 - experience_value = 7, 6 - gold = 3, 7 - is_alive = True}
dict_monsters = {1: 'dict_giant_rat', 2: 'dict_goblin', 3: 'dict_kobold'}

dict_giant_rat = {"name": "giant rat", "hit_points": 7, "to_hit": 4, "damage": [1, 2], "defense_rating": 11, "experience_value": 5, "gold": 3, "is_alive": True} 
dict_goblin = {"name": "goblin", "hit_points": 7, "to_hit": 4, "damage": [1, 5], "defense_rating": 13, "experience_value": 20, "gold": 5, "is_alive": True} 
dict_kobold = {"name": "kobold", "hit_points": 5, "to_hit": 4, "damage": [1, 3], "defense_rating": 12, "experience_value": 10, "gold": 7, "is_alive": True}

# I want to resolve the issue where the room descriptions are not displaying correctly. 

# Room descriptions currently 1 - 25 
dict_room_selection = {1: f"{text_bold}{text_color_green}Abandoned Guard Post{text_end}:\n{text_color_blue}A cramped chamber with a soot-stained hearth. Rusted weapons hang askew on the wall, and a splintered wooden table lies overturned in the corner.{text_end}", 2: f"{text_bold}{text_color_green}Hidden Alcove{text_end}:\n{text_color_blue}A narrow recess barely large enough to turn around in. A single shaft of light filters through a crack in the ceiling, illuminating a small, tarnished silver coin lying on the dusty floor.{text_end}", 3: f"{text_bold}{text_color_green}Forgotten Shrine:\n{text_end}{text_color_blue}A moss-covered altar dominates this small space. A chipped statue of an unknown deity stands upon it, and a half-burned candle flickers in a shallow pool of wax.{text_end}", 4: f"{text_bold}{text_color_green}Mushroom Forest{text_end}:\n{text_color_blue}A humid cavern filled with a bizarre assortment of fungi. Bioluminescent mushrooms glow softly, casting eerie shadows on the spongy floor. Towering toadstools reach the high ceiling, their caps dripping with condensation.{text_end}", 5: f"{text_bold}{text_color_green}Cavern Stream{text_end}:\n{text_color_blue}A subterranean river cuts through this rocky chamber. The rushing water echoes off the walls, and the air is thick with mist. Smooth stones line the banks, and the faint glow of cave crystals reflects in the dark water.{text_end}", 6: f"{text_bold}{text_color_green}Magma Chamber{text_end}:\n{text_color_blue}The heat is stifling in this volcanic chamber. Rivers of molten rock flow down the walls, feeding a central pool of bubbling magma. Jagged obsidian arcs bridge the gaps, allowing cautious passage across the fiery expanse.{text_end}", 7: f"{text_bold}{text_color_green}Underground Glade{text_end}:\n{text_color_blue}A hidden oasis beneath the earth. Sunlight streams through a fissure in the ceiling, illuminating a lush patch of moss and ferns. A crystal-clear pool shimmers in the center, its surface rippling with the movement of unseen fish.{text_end}", 8: f"{text_bold}{text_color_green}Ravaged Library{text_end}:\n{text_color_blue}This once-grand chamber now lies in ruins. Bookshelves lie scattered on the floor, their contents spilled and decaying. A few tattered tomes still cling to the walls, their pages whispering of forgotten knowledge.{text_end}", 9: f"{text_bold}{text_color_green}Ancient Laboratory{text_end}:\n{text_color_blue}Strange contraptions of glass and metal line the walls. A large, cracked table dominates the center of the room, stained with unknown substances. The air crackles with residual energy, and a faint buzzing sound emanates from the equipment.{text_end}", 10: f"{text_bold}{text_color_green}Crystal Caverns{text_end}:\n{text_color_cyan}Shimmering crystal formations line the walls of this vast chamber, refracting light into a dazzling display of colors. The air is cool and crisp, and the sound of dripping water echoes through the crystalline labyrinth.{text_end}", 11: f"{text_bold}{text_color_green}Sunken Treasury{text_end}:\n{text_color_blue}A waterlogged chamber filled with scattered coins and jewels glinting in the murky depths. A moss-covered chest lies half-buried in the silt, its lock rusted shut.{text_end}", 12: f"{text_bold}{text_color_green}Dusty Attic{text_end}:\n{text_color_blue}A cramped space filled with cobwebs and forgotten relics. A broken doll stares blankly from a pile of discarded toys, and a tattered tapestry hangs on the wall, depicting faded scenes of heroism.{text_end}", 13: f"{text_bold}{text_color_green}Abandoned Kitchen{text_end}:\n{text_color_blue}The remnants of a long-forgotten meal lie rotting on a cracked stone table. A chipped iron cauldron hangs above a cold hearth, and a swarm of flies buzzes around a pile of gnawed bones.{text_end}", 14: f"{text_bold}{text_color_green}Torture Chamber{text_end}:\n{text_color_blue}The air is thick with the stench of blood and fear in this grim room. Rusty chains dangle from the walls, and a bloodstained rack stands in the corner, its surface marred with deep gouges.{text_end}", 15: f"{text_bold}{text_color_green}Prison Cell{text_end}:\n{text_color_blue}A single barred window lets in a sliver of moonlight, illuminating the bare stone walls and cold iron cot. A rusty bucket rests in the corner, overflowing with foul-smelling water.{text_end}", 16: f"{text_bold}{text_color_green}Collapsed Temple{text_end}:\n{text_color_blue}Massive stone pillars lie shattered on the floor, their intricate carvings obscured by dust and debris. A gaping hole in the ceiling reveals a glimpse of the starry sky above.{text_end}", 17: f"{text_bold}{text_color_green}Poisonous Swamp{text_end}:\n{text_color_blue}A fetid pool of stagnant water fills this dimly lit cavern. Strange, glowing plants grow along the banks, their tendrils dripping with venomous sap. The air is thick with the buzzing of insects and the croaking of unseen creatures.{text_end}", 18: f"{text_bold}{text_color_green}Haunted Ballroom{text_end}:\n{text_color_blue}The music has long since faded, but the ghosts of past revelers still linger in this grand hall. Tattered banners hang from the ceiling, and cobwebs drape over the gilded mirrors. The floorboards creak with every step, and whispers echo through the empty space.{text_end}", 19: f"{text_bold}{text_color_green}Abandoned Armory{text_end}:\n{text_color_blue}Racks of rusted weapons line the walls of this once-proud chamber. Swords, spears, and axes lie scattered on the floor, their edges dulled by time and neglect. A thick layer of dust covers everything, giving the room an air of forgotten glory.{text_end}", 20: f"{text_bold}{text_color_green}Ancient Observatory{text_end}:\n{text_color_blue}A massive telescope points towards the heavens, its lens cracked and clouded. Charts and star maps litter the floor, their ink faded and illegible. The air is still and quiet, save for the occasional creak of the wooden floorboards.{text_end}", 21: f"{text_bold}{text_color_green}Bioluminescent Grotto{text_end}:\n{text_color_cyan}Glowing algae and phosphorescent crystals illuminate this subterranean cave, creating a magical underwater world. Strange, bioluminescent creatures dart through the crystal-clear water, their bodies glowing with an ethereal light.{text_end}", 22: f"{text_bold}{text_color_green}Floating Islands{text_end}:\n{text_color_cyan}A vast cavern filled with floating islands of rock and vegetation. Each island is a unique ecosystem, teeming with exotic plants and animals. Rope bridges connect the islands, allowing for cautious exploration of this aerial paradise.{text_end}", 23: f"{text_bold}{text_color_green}Ice Palace{text_end}:\n{text_color_cyan}A breathtaking palace carved entirely from ice. Icicles hang from the ceiling like chandeliers, and the walls are adorned with intricate frost patterns. The air is cold and crisp, and the sound of dripping water echoes through the icy halls.{text_end}", 24: f"{text_bold}{text_color_green}Lava Falls{text_end}:\n{text_color_cyan}A cascading waterfall of molten rock flows into a fiery pool below. Steam rises from the water, creating a dense fog that obscures the surrounding landscape. The roar of the falls is deafening, and the heat is intense.{text_end}", 25: f"{text_bold}{text_color_green}Living Forest{text_end}:\n{text_color_cyan}The trees in this ancient forest are alive, their branches reaching out to caress passersby. The ground is soft and spongy, and the air is filled with the sweet scent of blossoms. Strange, humanoid creatures made of bark and leaves wander through the undergrowth, their eyes glowing with an eerie light.{text_end}"}

# Room Exits {1: "Foward", 2: "Right", 3: "Left", 4: "Back"}
dict_room_exits = {1: "Foward", 2: "Right", 3: "Left", 4: "Back"}

def typed(string):
    for char in string:
        print(char, end='')
        time.sleep(.07)
#This is assigning the starting name, gender, and attribute points. 
def character_creation():
    player_gender = ""

    print(f"\n{text_color_blue}Before you can gather your wits about you, time slows to a stop and you are transported to an empty white void . . .\n\nYou blink your eyes a couple of times as they adjust to the void white space.\nThis space is devoid of any features to the point to where you can't tell the difference between the walls, floor, and ceiling\n(If there are walls and a ceiling). You are suddenly started by the sudden appearance of the{text_end} {text_color_purple}'Guiding Force'{text_end}.{text_color_blue} It has an androngenous appearance although the form is slightly feminie with a dual tone voice in unison, one feminine, the other masculine, as the{text_end} {text_color_purple}'Guiding Force'{text_end} {text_color_blue}seems to whisper directly into your mind{text_end}\n{text_color_purple}'Remember to just breathe. This is your inner soul space where . . .{text_end}{text_color_blue} \n\nthe form fades away from your left side\n\n . . . \n\n only to reapear on your right side\n\n . . . {text_end}{text_color_purple} \n\n'This is the space where you will increase your physical attributes.'\n'Once you have collected your thoughs . . .'\nPress {text_color_green}{text_bold}'Enter'{text_end}{text_color_purple} to continue:")
    input(f"{text_bold}{text_color_orange}> ")
    print(f"{text_end}")

    typed(f"\n{text_color_purple}What{text_end}{text_color_orange} 'Name' {text_end}{text_color_purple}do you wish to go by, brave soul?")
    time.sleep(1.5)
    typed(f"\nIf you don't decide on a name now I shall decide on one for you:{text_end}\n")
    player_name = input(f"{text_bold}{text_color_orange}> ")
    print(f"{text_end}")

    if len(player_name) == 0:
        typed(f"\n{text_color_purple}Your{text_end}{text_color_orange} 'Name' {text_end}{text_color_purple}shall be set as {text_end}{text_color_orange}'Soandso'{text_end}{text_color_purple}\nLet's move on the next question.")        
    else:
        player_character.name = player_name
        typed(f"{text_color_purple}Hello {text_end}{text_bold}{text_color_orange}{player_character.name}{text_end}.")
    typed(f"\n\n{text_color_purple}What {text_end}{text_color_orange}gender {text_end}{text_color_purple}do you identify as?\nIf you don't pick one I shall decide your gender for you:{text_end}\n")
    player_gender = input(f"{text_bold}{text_color_orange}> ")
    print(f"{text_end}")

    if len(player_gender) == 0:
        typed(f"\n{text_color_purple}Your {text_end}{text_color_orange}gender {text_end}{text_color_purple}shall be set as {text_end}{text_color_orange}'Genderless'{text_end}{text_color_purple}\nMoving on from the questions.{text_end}\n")
    else:
        player_character.gender = player_gender

        typed(f"{text_color_purple}Well, you do seem to resemble a{text_end}{text_bold}{text_color_orange} {player_character.gender}{text_end}.\n{text_color_purple}Anywho, moving on.\n")

        typed(f"\nNow, {text_end}{text_bold}{text_color_orange}{player_character.name}{text_end}{text_color_purple}, all of your base stats start off as{text_end}{text_color_orange}{text_bold} 10 {text_end}{text_color_purple}each. You have {text_end}{text_color_orange}{text_bold}10 {text_end}{text_color_purple}points to add to your stats.\nThe stats that you are concerned with are as follows:{text_end}\n")
        typed(f"{text_color_red}\nStrength:{text_end}{text_color_purple} This determines how hard you can hit and how easily you hit with melee weapons.\n")
        typed(f"Press{text_end}{text_color_red}{text_bold} 'Enter' {text_end}{text_color_purple}to continue:\n{text_end}")
        input(f"{text_bold}{text_color_orange}> ")
        print(f"{text_end}")

        typed(f"{text_color_blue}Dexterity: {text_end}{text_color_purple}This determines how well you can avoid attacks while also determining how well you can hit with ranged weapons.\n")
        input(f"Press{text_color_blue}{text_bold} 'Enter' {text_end}{text_color_purple}to continue:\n{text_end}{text_bold}{text_color_orange}> ")
        print(f"{text_end}")

        typed(f"{text_color_green}Constitution:{text_end}{text_color_purple} This determines how healthy you are and how well you can shrug off the effects of diseases, illnesses, and poisons.\n")
        input(f"Press{text_color_green}{text_bold} 'Enter' {text_end}{text_color_purple}to continue:\n{text_end}{text_bold}{text_color_orange}> ")
        print(f"{text_end}")
        time.sleep(2)



# Turned this into a method. Build in way to add stat points with levelups in the form of player_character.update_stats function in the Player() Class
def increase_stats(player_remaining_stat_points):
    print(f"You enter your soul space and are greeted by the {text_color_purple}'Guiding Force'{text_end}. She softly whispers into your mind with a distinctly feminine albeit a slightly electrically distorted voice.")
    while player_remaining_stat_points > 0:
        print(f"{text_color_purple}You have {text_end}{text_color_orange}{text_bold}{player_remaining_stat_points}{text_end}{text_color_purple} stat points remaining to be distributed.\n")
        print(f"Your current stats are as follows:{text_end}\n{text_color_red}Strength: {player_character.strength}{text_end}\n{text_color_blue}Dexterity: {player_character.dexterity}{text_end}\n{text_color_green}Constitution: {player_character.constitution}{text_end}\n{text_color_cyan}Max health: {player_character.hit_points_max}\n{text_end}")
        print(f"{text_color_purple}Your current stats bonues are as follows:{text_end}\n{text_color_red}Strength: {player_character.strength_bonus}{text_end}\n{text_color_blue}Dexterity: {player_character.dexterity_bonus}{text_end}\n{text_color_green}Constitution: {player_character.constitution_bonus}{text_end}\n")
        print(f"{text_color_purple}Please select from the following choices:{text_end}\n")
        time.sleep(1)
        player_stat_choice = input(f"1. {text_color_red}Strength{text_end}, 2. {text_color_blue}Dexterity{text_end}, or 3. {text_color_green}Constitution{text_end}\n{text_end}{text_bold}{text_color_orange}> ")
        print(text_end)
        if not player_stat_choice:
            print(f"\n{text_color_purple}You did not select{text_end} {text_color_red}Strength{text_end}, {text_color_blue}Dexterity{text_end}, or {text_color_green}Constitution{text_end}.")
            print(f"{text_color_purple}Please choose one of the stats above.{text_end}\n")
            continue
        player_stat_choice = int(player_stat_choice)
        if player_stat_choice == 1:
            player_stat_points_added = input(f"{text_color_purple}How many points of your remaining {text_end}{text_color_orange}{text_bold}{player_remaining_stat_points}{text_end}{text_color_purple} would you like to add to your {text_end}{text_color_red}{text_bold}Strength?{text_end}\n{text_bold}{text_color_orange}> ")
            print(f"{text_end}")
            player_stat_points_added = int(player_stat_points_added)
            if player_stat_points_added <= 0:
                print(f"\n{text_color_purple}You have opted to add 0 points to your {text_end}{text_color_red}{text_bold}Strength.{text_end}\n{text_color_purple}Change your mind did we?\n\nPlease make another selection.{text_end}")
            elif player_stat_points_added > player_remaining_stat_points:
                print(f"\n{text_color_purple}You have selected more points than what you have available.\nPlease select a number of points to add to your {text_end}{text_color_red}{text_bold}'Strength' {text_end}{text_color_purple}that is equal to or lower than your remaining {text_end}{text_color_orange}{text_bold}{player_remaining_stat_points} {text_end}{text_color_purple}point(s).\n")             
            else:
                update_strength = player_character.strength + player_stat_points_added
                print(f"\n{text_color_purple}You have opted to add {text_end}{text_color_orange}{text_bold}{player_stat_points_added} {text_end}{text_color_purple}to your current strength score of {text_end}{text_color_red}{text_bold}{getattr(player_character, 'strength')}. {text_end}{text_color_purple}This will make your new Strength score {text_end}{text_color_red}{text_bold}{update_strength}. {text_end}\n")
                player_character.update_stats("strength", update_strength)
                player_remaining_stat_points -= player_stat_points_added
                time.sleep(1.5)

        elif player_stat_choice == 2:
            player_stat_points_added = input(f"{text_color_purple}How many points of your remaining {text_end}{text_color_orange}{text_bold}{player_remaining_stat_points} {text_end}{text_color_purple}would you like to add to your {text_end}{text_color_blue}{text_bold}Dexterity?{text_end}\n{text_bold}{text_color_orange}> ")
            print(f"{text_end}")
            player_stat_points_added = int(player_stat_points_added)
            if player_stat_points_added <= 0:
                print(f"\n{text_color_purple}{text_bold}{player_character.name}, {text_end}{text_color_purple}you have opted to add 0 points to Dexterity.\nChange your mind did we?\n\nPlease make another selection.")
            elif player_stat_points_added > player_remaining_stat_points:
                print(f"\n{text_color_purple}{text_bold}{player_character.name}{text_end}{text_color_purple}, you have selected more points than what you have available.\nPlease select a number of points to add to your {text_end}{text_color_green}{text_bold}'Dexterity' {text_end}{text_color_purple}that is equal to or lower than your remaining {text_end}{text_color_orange}{text_bold}{player_remaining_stat_points} {text_end}{text_color_purple}point(s).\n")             
            else:
                update_dexterity = player_character.dexterity + player_stat_points_added
                print(f"\n{text_color_purple}{text_bold}{player_character.name}, {text_end}{text_color_purple}you have opted to add {text_end}{text_color_orange}{text_bold}{player_stat_points_added} {text_end}{text_color_purple}to your current Dexterity score of {text_end}{text_color_green}{text_bold}{player_character.dexterity}. {text_end}{text_color_purple}This will make your new Dexterity score {text_end}{text_color_green}{text_bold}{update_dexterity}.{text_end}\n")
                player_character.update_stats("dexterity", update_dexterity)
                player_remaining_stat_points -= player_stat_points_added
                time.sleep(1.5)

        elif player_stat_choice == 3:
            player_stat_points_added = input(f"{text_color_purple}How many points of your remaining {text_end}{text_color_orange}{text_bold}{player_remaining_stat_points} {text_end}{text_color_purple}would you like to add to your {text_end}{text_color_green}{text_bold}Constitution?{text_end}\n{text_bold}{text_color_orange}> ")
            print(f"{text_end}")
            player_stat_points_added = int(player_stat_points_added)
            if player_stat_points_added <= 0:
                print(f"\n{text_color_purple}{text_bold}{player_character.name}{text_end}{text_color_purple}, you have opted to add 0 point to your {text_end}{text_color_green}{text_bold}Constitution.\n{text_end}{text_color_purple}Change your mind did we?\n\nMake another selection.")
            elif player_stat_points_added > player_remaining_stat_points:
                print(f"\n{text_color_purple}{text_bold}{player_character.name}{text_end}{text_color_purple}, you have selected more points than what you have available.\nPlease select a number of points to add to your {text_end}{text_color_green}{text_bold}'Constitution' {text_end}{text_color_purple}that is equal to or lower than your remaining {text_end}{text_color_orange}{text_bold}{player_remaining_stat_points} {text_end}{text_color_purple}point(s).\n")             
            else:
                update_constitution = player_character.constitution + player_stat_points_added
                print(f"\n{text_color_purple}{text_bold}{player_character.name}, {text_end}{text_color_purple}you have opted to add {text_end}{text_color_orange}{text_bold}{player_stat_points_added} {text_end}{text_color_purple}to your current {text_end}{text_color_green}{text_bold}Constitution{text_end}{text_color_purple} score of {text_end}{text_color_green}{text_bold}{player_character.constitution}{text_end}{text_color_purple}. This will make your new {text_end}{text_color_green}{text_bold}Constitution{text_end}{text_color_purple} score {update_constitution}.\n")
                player_remaining_stat_points -= player_stat_points_added
                player_character.update_stats("constitution", update_constitution)
                player_character.hit_points += constitution_bonus
                player_character.hit_points_max += constitution_bonus
                time.sleep(1.5)

        else:
            print(f"\n{text_color_purple}{text_bold}{dict_player_stats['name']}{text_end}{text_color_purple}, you did not select {text_end}{text_color_red}{text_bold}Strength, {text_end}{text_color_blue}{text_bold}Dexterity, {text_end}{text_color_purple}or {text_end}{text_color_green}{text_bold}Constitution.{text_end}")
            print(f"{text_color_purple}Please choose one of the stats above.\n")
    
    print(f"The {text_color_purple}'Guiding Force'{text_end} smiles at you and breaks apart as tiny pixilated cubes that scatter away in the wind before your eyes over the course of a second or two.\nYou blink and the plain white void of a room is once again replaced with the lovely smell of damp, rot, and musty smell of your new reality.\n\n{text_bold}{center_text("\nThe dungeon\n")}\n\n{text_end}")



# Dice Roller Function
# Simply Roll_Dice(number of dice, die value. There is a feature to set silent to False and it will tell you the die roll result along with the total of all of the dice rolled. )
def Roll_Dice(dice_number, dice_type, silent = True):
    dice_roll_total = 0
    die_number = 1
    if dice_number == 1:
        die_roll = random.randint(1, dice_type)
        if not silent:
             print(f"Rolling '{dice_number}d{dice_type}'.")
             print(f"The die roll is: {die_roll}")
             dice_roll_total += die_roll
        else:
             dice_roll_total += die_roll

    else:
        die_number = 1
        for _ in range(dice_number):
            die_roll = random.randint(1, dice_type)
            if not silent:
                 print(f"Rolling '{dice_number}d{dice_type}'.")
                 print(f"Die number {die_number}'s roll is: {die_roll}")
                 die_number += 1
                 dice_roll_total += die_roll
            else:
                 die_number += 1
                 dice_roll_total += die_roll
    if not silent:
        print(f"The roll total was {dice_roll_total}")
    return dice_roll_total



# Establishing the class object for the player.
class Player:

    # Instantiate the player character, starting stats, and starting equipment.
    def __init__(self, dict_player_stats):
        self.dict_player_stats = dict_player_stats
        for key, value in dict_player_stats.items():
            setattr(self, key, value)
    
    def __repr__(self):
        return f'PlayerCharacter("All you know is that you are a {self.race} {self.gender} and you think that your name is \'{self.name}\'\nAt least you think that it is.")'
    
    # Display the players currently held inventory
    def check_inventory(self):
        self.dict_player_equipment = dict_player_equipment
        print("\n\nYou have the following items in your inventory:\n")
        for key, value in zip(dict_player_equipment.keys(), dict_player_equipment.values()):
            print(f"{text_bold}{key:14}: {text_color_orange}{value}{text_end}")
            
    # Example stat update logic
    # for stat in dict_player_stats:
    def update_stats(self, stat, value):
        self.dict_player_equipment = dict_player_equipment
        self.dict_stat_bonues = dict_stat_bonues
        self.dict_armors = dict_armors
        setattr(player_character, stat, value)
        player_score_bonus = getattr(player_character, stat)
        stat_bonus = dict_stat_bonues[player_score_bonus]
        setattr(player_character, stat + "_bonus", stat_bonus)
        if stat == 'constitution':
            player_character.hit_points = player_character.hit_points + stat_bonus
            player_character.hit_points_max = player_character.hit_points_max + stat_bonus
        player_armor_defence = dict_player_equipment["armor"]
        player_defense = 10 + getattr(player_character, "dexterity_bonus") + dict_armors[player_armor_defence][0]
        setattr(player_character, "player_defense_rating", player_defense)

    # Display the list of options a player can do.
    # Temporarily on hold until I can figure out a better way to implement this function for displaying a main menu for a player to select.
    '''def player_menu_main(self):
        self.dict_menu_main = dict_menu_main
        print("Select from the options below:\n")
        for key, value in dict_menu_main.items():
            print(f"{key}: {value}", end="  ")
        character_selection = input("\n: ")
        character_selection = character_selection.upper()
        return character_selection
        input("\n\nPress Enter to Continue:\n{text_bold}{text_color_orange}> ")
        print(f"{text_end}")
    '''
    # Display the list of options a player can do during a fight
    # Temporarily on hold until I can figure out a better way to implement this function.
    '''def player_menu_fight(self):
        self.dict_menu_fight = dict_menu_fight
        print("Select from the options below:\n")
        for key, value in dict_menu_fight.items():
            print(f"{key}: {value}", end="  ")
        input("\n\nPress Enter to Continue:\n{text_bold}{text_color_orange}> ")
        print(f"{text_end}")
    '''
    # Attack Code using the standard D20 system. Roll 1d20 + attack bonus + attack stat bonus >= Defenders Defence/AC rating.
    def attack(self, attack_type):
        self.attack_type = attack_type
        self.dict_player_equipment = dict_player_equipment
        if attack_type == "melee":
            if dict_player_equipment["weapon_melee"] == "none":
                print("You are not currently holding a melee weapon")
                to_hit_monster = 0
            else:
                # ************************** This still shows the giant rat instead of the current enemy ******************************
                #print(f"You attack a {text_bold}{text_color_orange}{current_enemy.name}{text_end} with your {text_bold}{dict_player_equipment["weapon_melee"]}{text_end}\n")
                die_roll = Roll_Dice(1, 20)
                attack_bonus = player_character.player_attack_bonus + player_character.strength_bonus
                to_hit_monster = die_roll + attack_bonus
                #print(f"You attempt to strike a {current_enemy.name} with your melee weapon.\n")
        else:
            if dict_player_equipment["weapon_ranged"] == "none":
                print("You are not currently holding a ranged weapon.")
                to_hit_monster = 0
            else:
                #print(f"You attack a {text_bold}{text_color_orange}{current_enemy.name}{text_end} with your {text_bold}{dict_player_equipment["weapon_ranged"]}{text_end}")
                die_roll = Roll_Dice(1, 20)
                attack_bonus = player_character.player_attack_bonus + player_character.dexterity_bonus
                to_hit_monster = die_roll + attack_bonus
        return to_hit_monster
    
    # This is for adding in some healing potions
    def quaff(self):
        print("You quaff a potion.")
        healed_amount = Roll_Dice(2, 4, True)
        total_healed = healed_amount + player_character.constitution_bonus
        possible_healed_amount = player_character.hit_points + total_healed
        if possible_healed_amount > player_character.hit_points_max:
            player_character.hit_points = player_character.hit_points_max
            over_heal_amount = possible_healed_amount - player_character.hit_points_max           
            print(f"You attempted to healed for {text_color_green}{text_bold}{total_healed}{text_end} hit points. This exceeds your maximum hit point total.\nYou attempted to overheal by {text_color_green}{text_bold}{over_heal_amount}{text_end} hit points.")
            print(f"\nYou now have {text_color_green}{text_bold}{player_character.hit_points}{text_end} hit points.\n")
        else:
            player_character.hit_points += healed_amount
            print(f"You were healed by {text_color_green}{text_bold}{healed_amount}{text_end} hit points.\nYou now have {text_color_green}{text_bold}{player_character.hit_points}{text_end} hit points.")



player_character = Player(dict_player_stats)



class Monster:
    def __init__(self, current_enemy):
        for key, value in current_enemy.items():
            setattr(self, key, value)
    def attack(self):
        die_roll = Roll_Dice(1, 20)
        to_hit_player = die_roll + current_enemy.to_hit
        return to_hit_player
    


def check_level():
    if player_character.experience >= dict_level_experience[player_character.level]:
        player_character.level += 1
        print(f"{text_bold}Congratulations!{text_end}\nYou have ascended to the next level.\n")
        time.sleep(1.5)
        print(f"You are now level{text_bold}{text_color_orange} {player_character.level}{text_end}.\n")
        time.sleep(1.5)
        print(f"You have gained{text_color_orange}{text_bold} 3 {text_end}points to use to increase your stats.")
        increase_stats(3)
        hit_points_gained = Roll_Dice(2, 4) + player_character.constitution_bonus
        hit_points_minimum = 3 + player_character.constitution_bonus
        if hit_points_gained < hit_points_minimum:
            player_character.hit_points_max += hit_points_minimum
            player_character.hit_points += hit_points_minimum
            print(f"You have gained {text_color_orange}{text_bold}{hit_points_minimum}{text_end} additional hitpoints for the minimum amount to gain.")
            print("What can I say? You rolled horribly bad that I had to intervene")
            print("I took pity on you.\n\n\nYou're welcome. Happy hunting.")
        else:
            player_character.hit_points_max += hit_points_gained
            player_character.hit_points += hit_points_gained
            print(f"You have gained {text_color_orange}{text_bold}{hit_points_gained}{text_end} additional maximum hitpoints.")
        print(f"{text_color_orange}{text_bold}{player_character.name}{text_end}, you now have a total of {text_color_cyan}{text_bold}{player_character.experience}{text_end} points of experience.\n")
        experience_total_needed = dict_level_experience[player_character.level]
        experience_to_next_level = experience_total_needed - player_character.experience
        print(f"As a level {text_color_orange}{text_bold}{player_character.level}{text_end} person, you will need {text_color_cyan}{text_bold}{experience_to_next_level}{text_end} points until your next level up.")
        


def combat(player_character, current_enemy):
    while current_enemy.hit_points> 0 and player_character.hit_points > 0:
        print(f"You are fighting a {text_bold}{text_color_orange}{current_enemy.name}{text_end}.\n")
        print("What would you like to do?\n")
        print(f"1. {text_color_red}Attack - Melee{text_end}")
        print(f"2. {text_color_blue}Attack - Ranged{text_end}")
        print(f"3. {text_color_green}Quaff a Potion{text_end}")
        print(f"4. {text_color_red}Flee{text_end}")

        choice = input(f"{text_bold}{text_color_orange}> ")
        print(f"{text_end}")

        time.sleep(1.5)

        if choice == '1':
            to_hit_monster = player_character.attack("melee")
            if to_hit_monster >= current_enemy.defense_rating:
                equiped_weapon = dict_player_equipment["weapon_melee"]
                number_of_dice = dict_weapons_melee[equiped_weapon][0]
                type_of_dice = dict_weapons_melee[equiped_weapon][1]
                ability_modifier = player_character.strength_bonus
                damage_to_monster = Roll_Dice(number_of_dice, type_of_dice) + ability_modifier
                print(f"\nYou strike the {text_color_orange}{text_bold}{current_enemy.name}{text_end} for {text_color_red}{text_bold}{damage_to_monster}{text_end} damage.\n\n")
                current_enemy.hit_points -= damage_to_monster
                if current_enemy.hit_points <= 0:
                    print(f"You defeated the {text_bold}{text_color_orange}{current_enemy.name}{text_end}!\n")
                    print(f"You have gained {text_color_cyan}{text_bold}{current_enemy.experience_value}{text_end} points of experience.\n")
                    player_character.experience += current_enemy.experience_value
                    print(f"You currently have a total of {text_color_cyan}{text_bold} {player_character.experience}{text_end} experience points in total\n")
                    print(f"You have found {text_color_orange}{text_bold}{current_enemy.gold}{text_end} coins left by the filthy creature.\n")
                    new_gold_total = current_enemy.gold + dict_player_equipment["gold"]
                    dict_player_equipment.update({"gold": new_gold_total})
                    print(f"You currently hold {text_color_orange}{text_bold}{dict_player_equipment['gold']}{text_end} pieces of gold.\n")
                    print(f"You currently have{text_color_green}{text_bold} {player_character.hit_points}{text_end} hit points remaining.\n")
                    check_level()
                    current_enemy = None
                    return True # Player wins
                
        elif choice == '2':
            to_hit_monster = player_character.attack("ranged")
            if to_hit_monster >= current_enemy.defense_rating:
                equiped_weapon = dict_player_equipment["weapon_ranged"]
                number_of_dice = dict_weapons_ranged[equiped_weapon][0]
                type_of_dice = dict_weapons_ranged[equiped_weapon][1]
                ability_modifier = player_character.dexterity_bonus
                damage_to_monster = Roll_Dice(number_of_dice, type_of_dice) + ability_modifier
                print(f"\nYou hit the {text_color_orange}{text_bold}{current_enemy.name}{text_end} for {text_color_red}{text_bold}{damage_to_monster}{text_end} damage.\n\n")
                current_enemy.hit_points -= damage_to_monster
                if current_enemy.hit_points <= 0:
                    print(f"You defeated the {text_bold}{text_color_orange}{current_enemy.name}{text_end}!")
                    print(f"You have gained {text_color_cyan}{text_bold}{current_enemy.experience_value}{text_end} points of experience.")
                    player_character.experience += current_enemy.experience_value
                    print(f"You currently have a total of {text_color_cyan}{text_bold} {player_character.experience}{text_end} experience points in total\n")
                    print(f"You have found {text_color_orange}{text_bold}{current_enemy.gold}{text_end} coins left by the filthy creature.\n")
                    new_gold_total = current_enemy.gold + dict_player_equipment["gold"]
                    dict_player_equipment.update({"gold": new_gold_total})
                    print(f"You currently hold {text_color_orange}{text_bold}{dict_player_equipment['gold']}{text_end} pieces of gold.\n")
                    print(f"You currently have{text_color_green}{text_bold} {player_character.hit_points}{text_end} hit points remaining.\n")
                    check_level()
                    current_enemy = None
                    return True # Player wins
                
        elif choice == '3':
            player_character.quaff()

        elif choice == '4':
            print(f"You flee from the battle against a {current_enemy.name}")
            return False # Player flees
        
        else:
            print("You have made an invalid choice.")
            print("While you are standing around looking dumbfounded for a moment while you plan your next move.")
            print(f"You find that a {text_color_orange}{text_bold}{current_enemy.name}{text_end} . . . is not so patient.\n")
        # Enemy's turn
        if current_enemy.hit_points > 0:
            print(f"A {text_color_orange}{text_bold}{current_enemy.name}{text_end} attacks you:\n")
            to_hit_player = current_enemy.attack()
            if to_hit_player >= player_character.player_defense_rating:
                number_of_dice = current_enemy.damage[0]
                type_of_dice =  current_enemy.damage[1]
                damage_to_player = Roll_Dice(number_of_dice, type_of_dice)
                print(f"A {text_color_orange}{text_bold}{current_enemy.name}{text_end} has hit you for {text_color_red}{text_bold}{damage_to_player}{text_end} points of damage.\n")
                player_character.hit_points -= damage_to_player
                print(f"You currently have{text_color_green}{text_bold} {player_character.hit_points}{text_end} hit points remaining.\n")
                if player_character.hit_points <= 0:
                    player_character.is_alive = False
                    print(f"You have succumbed to your wounds inflicted by a {text_bold}{text_color_orange}{current_enemy.name}{text_end}")
                    time.sleep(2)
                    print(f"You have {text_bold}{text_color_red}died{text_end}.")
                    time.sleep(2)
                    input(f"Press {text_color_green}{text_bold}'Enter' to exit.\n{text_end}{text_bold}{text_color_orange}> ")
                    print(f"{text_end}")
                    time.sleep(2)
                    print(f"{text_color_purple}Fare thee well my latest test subje. . . I mean {text_color_orange}{text_bold}'{player_character.name}'{text_end}.")
                    time.sleep(2.5)
                    exit()
            else:
                print(f"A {current_enemy.name} has missed you.\n")



# List current stats and inventory.
#dict_player_stats = {"name", "gender": "Gender Nil", "race": "Human", "strength": 10, "strength_bonus": strength_bonus, "dexterity": 10, "dexterity_bonus": dexterity_bonus, "constitution": 10, "constitution_bonus": constitution_bonus, "player_defense_rating": player_defense, "player_attack_bonus": player_attack_bonus, "level": 1, "experience": 0, "hit_points": hit_points, "is_alive": True}
def current_stats_and_inventory():
    typed(f"Your current stats are as follows:\n{text_color_red}Strength:\t{player_character.strength}{text_end}{text_color_blue}\nDexterity:\t{player_character.dexterity}{text_end}{text_color_green}\nConstitution:\t{player_character.constitution}{text_end}\n")
    time.sleep(1.5)
    typed(f"Your current stat bonuses are as follows:\n{text_color_red}Strength:\t{player_character.strength_bonus}{text_end}{text_color_blue}\nDexterity:\t{player_character.dexterity_bonus}{text_end}{text_color_green}\nConstitution:\t{player_character.constitution_bonus}{text_end}\n")
    time.sleep(1.5)
    player_character.check_inventory()

# Method to center the text in the screen based on the longest line.
def center_text(text, width=-1):
  lines = text.split('\n')
  width = max(map(len, lines)) if width == -1 else width
  return '\n'.join(line.center(width) for line in lines)


# Main code below here.
##### Main #####

#os.system('cls' if os.name == 'nt' else 'clear')

# The story thus far ...


print(center_text(text_color_cyan + "Welcome adventurer!\n\nWelcome to your final days.\n\nYou have become the latest test subject of the mad wizard Professor Bon Von Jovian" + text_end, 80))

print(text_color_blue + """
  
      
You have awoken in a cold, dark, and musty room.
The only sound is that of the dripping of water in the distance.
As your vision clears and you shake the cobwebs from your head, you begin
to recall the events leading up to this point. You were at an office party when 
you started to feel ill. You remember someone claiming to be a doctor had offered
to help you. Your world faded to black after accepting his help.""" + text_end)

input(f"Press {text_color_blue}{text_bold}'Enter'{text_end} when you are ready to move on.\n{text_bold}{text_color_orange}> ")
print(f"{text_end}")



character_creation()

increase_stats(player_remaining_stat_points)

print(center_text(f"\n\n{text_color_cyan}This is where the adventure begins.\n\nYou poor, poor, lost test subje ... err ... uhhhmmmm ... soul, yeeeaaah.\nI meant soul, you poor, poor, lost soul.{text_end}\n\n"))
current_stats_and_inventory()
input(f"{text_color_cyan}Press{text_end} {text_color_green}{text_bold}'Enter'{text_end}{text_color_cyan} to continue with your adventure.{text_end}\n{text_bold}{text_color_orange}> ")
print(f"{text_end}")



current_enemy = Monster(dict_giant_rat)



print(text_color_blue + """\n
As you look around the room you see that you are in a small rectangular room
made with rough stone walls and at one time it looks to have been a pantry. As you
investigate the supposed pantry, you realize that you are only wearing some very basic garments.
No, they are closer akin to dirty rags instead of actual clothes.

What'ev ... as you look around the room you find a rusted old chef's knife and a few rusted throwing knives.
While lost in thought wondering who would have left such a rusted piece of junk here you snap out of your thoughts 
as an 'R' 'O' 'U' 'S' or Rodent of Unusual Size scurries across the floor and glares at you hungrily eliciting a 
not so small yelping from you. You hear the juxting of the rather large, and sharp looking teeth as the, 
'R' 'O' 'U' 'S' or ... in laymen's terms ... a giant rat prepares to make a meal out of your leg. 
You grab the rusty chef's knife and ...
      
As you prepare to fight for your live, you realize . . . that one of you two is on the menu for supper tonight.
And you are pretty sure that you would rather it be this rodent instead of you that's on the menu tonight \ today, 
you know you can't tell what time of day it is here while trapped in this area as there are 
no windows or any indicators as to whether it is day or night outside of this place.\n""" + text_end)

print(f"{text_color_cyan}\nWith resolve in your eyes you take a breath and steel your courage deciding that it won't be you that's on the dinner menu tonight.\nPrepare to fight as if your life depends on it while you face a {text_color_orange}{text_bold}{current_enemy.name}{text_end}.\n\n{text_color_red}{text_bold}Because it does.{text_end}{text_color_cyan}\n\nGood Luck.\n\nPress {text_color_green}{text_bold}'Enter'{text_end}{text_color_cyan} to continue:")
input(f"{text_bold}{text_color_orange}> ")
print(text_end)



combat(player_character, current_enemy)



def main():

    while player_character.hit_points > 0:

        # grue = False
        # global current_enemy
        # current_enemy = None
        # del current_enemy
        def room_description():
            current_enemy = None
            random_room_number = random.choice(list(dict_room_selection.keys()))
            #room_description_choice = {dict_room_selection[random_room_number]}
            print(f"\n\n{text_color_cyan}As you enter the new room and scan your surroundings:\n{text_end}")
            print(dict_room_selection.get(random_room_number))
            if random.random() < 0.18:
                print(f"\n\n{text_color_blue}{text_bold}There! Out of the corner of your eye you spot something that does not belong here.{text_end}")
                mob = dict_monsters[Roll_Dice(1, len(dict_monsters), True)]
                mob = globals()[mob]
                current_enemy = Monster(mob)
                current_enemy.isAlive = True
                print(f"\nA {text_bold}{text_color_orange}{current_enemy.name} {text_end}is poised, ready to strike!\n")
                combat(player_character, current_enemy)
                return current_enemy, room_description_choice
            else:
                print(f"\n{text_color_green}You are alone in the room with only your thoughts and fears to keep you company.{text_end}\n\n")
            return room_details
        
        room_description()

        print(f"{text_color_cyan}")
        print("After looking around the room you decide to move on.\nWhich way shall you go?\n")
        print("1. Door going forward?")
        print("2. Door to the Right?")
        print("3. Door to the Left?")
        print("4. View the room description again.")
        print(f"5. Turn around and go back the way you came?{text_end}")
        choice = input(f"{text_bold}{text_color_orange}> ")
        print(f"{text_end}")



        if choice == "1":
            print("You move to the far end of the room.\nYou are unable to see past the black veil made of moving shadows that are obstructing view into the room.\nWith a deep breath, you step through the doorway.")
            room_description()
        elif choice == "2":
            print("You move to the doorway on the right side of the room.\nYou are unable to see past the black veil made of moving shadows that are obstructing view into the room.\nWith a deep breath, you step through the doorway.")
            room_description()
        elif choice == "3":
            print("You move to the doorway on the left side of the room.\nYou are unable to see past the black veil made of moving shadows that are obstructing view into the room.\nWith a deep breath, you step through the doorway.")
            room_description()
        elif choice == "4":
            print("You look around the room again.")
            print(room_description_choice)
            continue
        elif choice == "5":
            print(f"\n{text_color_blue}{text_bold}As you turn around to go back through the door that you just came through everything turns black.\nNo matter where you look, all you see is blackness.\nThe moment you take a step in the blinding darkness . . .")
            time.sleep(1.5)
            print(center_text(f"A grue eats you!\nYou have died and your adventure has come to an end.{text_end}"))
            time.sleep(2)
            input(f"Press{text_color_green}{text_bold} 'Enter'{text_end} to exit.\n{text_bold}{text_color_orange}> ")
            print(f"{text_end}")
            exit()
        else:
            room_description()



if __name__ == "__main__":
    main()
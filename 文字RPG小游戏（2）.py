import random

player={"hp":100,
        "max_hp":100,
        "atk":10,
        "def":5,
        "level":1,
        "exp":0,
        "exp_to_next":100,
        "mp":50,
        "max_mp":50}

def level_up(player): 
    player["max_hp"]+=20
    player["hp"]=player["max_hp"]
    player["atk"]+=5
    player["def"]+=3
    player["level"]+=1
    player["exp"]=0
    player["exp_to_next"]+=50
    player["max_mp"]+=10
    player["mp"]=player["max_mp"]
    print(f"恭喜升级！Lv{player['level']}!")

monsters={"普通怪":{"hp":80,"atk":10,"exp":20,"def":3,"drop":["药水"]},
          "精英怪":{"hp":120,"atk":20,"exp":50,"def":5,"drop":["药水"]},
          "Boss":{"hp":200,"atk":35,"exp":100,"def":8,"drop":["药水"]}}


def gain_exp(player,amount):
        
    player["exp"]+=amount
    while player["exp"]>=player["exp_to_next"]:
        player["exp"]-=player["exp_to_next"]
        level_up(player)

def calculate_damage(attacker,defender):
    return max(1,attacker["atk"]-defender["def"])
    
def apply_damage(target,damage):
    target["hp"]-=damage

def is_alive(target):
    return target["hp"]>0

def attack(attacker,defender,multiplier=1):
    base=calculate_damage(attacker,defender)
    damage=int(base*multiplier)
    apply_damage(defender,damage)
    return damage

def check_battle_result(player,monster,bag):
    if monster["hp"]<=0:
            gain_exp(player,monster["exp"])
            drop=random.choice(monster["drop"])

            print("你打败了怪物！")
            print("你获得了：",drop)

            bag[drop]=bag.get(drop,0)+1
            return "win"
            
    if player["hp"]<=0:
            player["hp"]=0
            print("你被怪物打败了！")
            return "lose"
    
    return None
       

def use_potion(player,bag):
    if "药水" in bag and bag["药水"]>0:
        player["hp"]+=30
        if player["hp"]>=player["max_hp"]:
            player["hp"]=player["max_hp"]
        bag["药水"]-=1
        print("你回复了30血！")

    else:
        print("你没有药水！")

def skill_big_attack(player,monster,monster_type):
    if random.random()<0.6:
        damage=attack(player,monster,3)
        print(f"你使用了大招！造成了{damage}伤害！")
    else:
        apply_damage(player,20)
        print("大招失败！你被反击掉20血！")

def skill_heal(player,monster,monster_type):
    player["hp"]+=30
    if player["hp"]>player["max_hp"]:
        player["hp"]=player["max_hp"]
    print("你恢复了30血！")

def resolve_rps(choice,computer):
    if choice==computer:
        return "draw"
    
    elif ((choice=="剪刀" and computer=="布")or
          (choice=="布" and computer=="石头")or
          (choice=="石头" and computer=="剪刀")):
        return "win"

    else:
        return "lose"

def skill_normal_attack(player,monster,monster_type):
    choices=["石头","剪刀","布"]
    choice=input("出招（剪刀 石头 布）：")
    computer=random.choice(choices)
    print("怪物出了：",computer)

    result = resolve_rps(choice, computer)

    if result=="draw":
        print("平局！")

    elif result=="win":
        damage=attack(player,monster,2)
        print(f"你造成了{damage}点伤害！")

        if random.random()<0.3:
            if not any(s["type"]=="poison" for s in monster["status"]):
                monster["status"].append({"type":"poison","duration":3})
                print("怪物中毒了！")

            else:
                print("怪物已经中毒了！")

        if random.random()<0.2:
            if not any(s["type"]=="stun" for s in monster["status"]):
                monster["status"].append({"type":"stun","duration":1})
                print("怪物被眩晕了！")

    elif result=="lose":
        damage=attack(monster,player)
        print(f"你被攻击！掉了{damage}血！")

        if random.random() < 0.2:
            if not any(s["type"] == "stun" for s in player["status"]):
                player["status"].append({"type": "stun","duration": 1})
                print("你被怪物眩晕了！")

skills={"普通攻击":skill_normal_attack,
        "大招":skill_big_attack,
        "治疗":skill_heal}

def process_status(target):
    for status in target["status"][:]:
        if status["type"]=="poison":
            damage=5
            apply_damage(target,damage)
            print(f"{status['type']}效果触发！造成{damage}伤害！") 

        elif status["type"] == "stun":
            print("眩晕效果中...")

        status["duration"]-=1

        if status["duration"]<=0:
            target["status"].remove(status)
            print(f"{status['type']}效果结束！")

def is_stunned(target):
    return any(s["type"]=="stun" for s in target["status"])

def display_skills(skill_map):
    for key,data in skill_map.items():
            name=data["name"]
            cd=data["current_cd"]
            cost=data["cost"]

            if cd>0:
                print(f"{key}{name}(冷却：{cd}|Mp:{cost})")
            else:
                print(f"{key}{name}(Mp:{cost}✅)")
            


def battle(player,bag):
    monster_type=random.choice(list(monsters.keys()))
    monster=monsters[monster_type].copy()
    monster["status"]=[]
    player["status"]=[]

    skill_map={ "1":{"name":"普通攻击","cd":0,"current_cd":0,"cost":0},
                "2":{"name":"大招","cd":2,"current_cd":0,"cost":10},
                "3":{"name":"治疗","cd":1,"current_cd":0,"cost":5}}

    while True:
        for s in skill_map.values():
            if s["current_cd"]>0:
                s["current_cd"]-=1

        process_status(player)
        process_status(monster)

        result = check_battle_result(player, monster, bag)
        if result:
            return result

        if is_stunned(player):
            print("你被眩晕了，无法行动！")

            result = check_battle_result(player, monster, bag)
            if result:
                return result
            continue

        print("你遇到了：",monster_type)
        print("\n你的血量：",player["hp"],"怪物的血量：",monster["hp"])
        print(f"Mp:{player['mp']}|{player['max_mp']}")
        print("状态：",player["status"])

        display_skills(skill_map)
        print("4 用药水")

        skill=input("请选择技能：")

        if skill in skill_map:
            skill_data=skill_map[skill]

            if skill_data["current_cd"]>0:
                print("技能冷却中！")
                continue

            if player["mp"]<skill_data["cost"]:
                print("mp不足！")
                continue

            skill_name=skill_data["name"]
            skills[skill_name](player,monster,monster_type)

            skill_data["current_cd"]=skill_data["cd"]
            player["mp"]-=skill_data["cost"]


        elif skill=="4":
            use_potion(player,bag)
            
        else:
            print("技能输入错误！")
            continue

        result=check_battle_result(player,monster,bag)
        if result:
            return result
    
bag={}
gold=0

while True:
    
    print("==="*3,("你来到了新的一局"),"==="*3)
    print(f"Lv.{player['level'] } Hp:{player['hp']}/{player['max_hp']} Exp:{player['exp']}/{player['exp_to_next']}")

    print("你发现了一个山洞")
    choice=input("1 进入 2 离开 3 查看背包 0 退出：")

    if choice=="0":
        print("你已退出游戏！")
        break

    elif choice=="1":
        result=battle(player,bag)
        if result=="win":
            gold+=100
            print("你获得了奖励！+100金币！")
            print("当前金币",gold)
            print(f"当前经验值：{player['exp']}")

        elif result=="lose":
            print("游戏结束！")

    elif choice=="2":
        print("你离开了山洞")

    elif choice=="3":
        print("你的背包：")
        if not bag:
            print("空")

        else:
            for item in bag:
                print(item,"X",bag[item])

    else:
        print("输入错误！")
        continue

import os
import json
import time
import random
import signal
import sys

SAVE_FILE = "save.json"

class Pet:
    def __init__(self, name="小可爱"):
        self.name = name
        self.hunger = 80          # 饱腹度 0-100
        self.happiness = 60       # 快乐度 0-100
        self.energy = 70          # 精力 0-100
        self.age = 0              # 年龄
        self.is_sleeping = False  # 是否在睡觉

    def feed(self):
        if self.is_sleeping:
            print(f"{self.name}正在睡觉，不想吃东西")
            return
        self.hunger = min(100, self.hunger + 20)
        self.happiness = min(100, self.happiness + 5)
        self.energy = max(0, self.energy - 5)
        print(f"你喂了{self.name}，饱腹度+20")

    def play(self):
        if self.is_sleeping:
            print(f"{self.name}正在睡觉，别吵醒它")
            return
        if self.energy < 10:
            print(f"{self.name}太累了，玩不动")
            return
        self.happiness = min(100, self.happiness + 15)
        self.energy = max(0, self.energy - 15)
        self.hunger = max(0, self.hunger - 10)
        print(f"你和{self.name}玩了一会儿，快乐度+15")

    def sleep_toggle(self):
        self.is_sleeping = not self.is_sleeping
        if self.is_sleeping:
            print(f"{self.name}开始睡觉了 zzz...")
        else:
            print(f"{self.name}醒了！")
            self.energy = min(100, self.energy + 30)

    def tick(self):
        """随时间流逝自动变化"""
        if self.is_sleeping:
            self.energy = min(100, self.energy + 5)
            self.hunger = max(0, self.hunger - 2)
        else:
            self.hunger = max(0, self.hunger - 3)
            self.happiness = max(0, self.happiness - 2)
            self.energy = max(0, self.energy - 1)

        if self.hunger < 20 and not self.is_sleeping:
            self.happiness = max(0, self.happiness - 3)

        if random.random() < 0.02:  # 偶尔增加年龄
            self.age += 1

    def get_mood(self):
        """根据状态判断心情"""
        if self.hunger < 20:
            return "饿"
        if self.happiness < 25:
            return "难过"
        if self.energy < 20:
            return "累"
        if self.happiness > 75:
            return "开心"
        return "平静"

    def get_appearance(self):
        """根据状态返回不同的ASCII图案"""
        mood = self.get_mood()
        if self.is_sleeping:
            return [
                "  zZz  ",
                " ┌────┐",
                " │ ◕ᴗ◕ │",
                " │  u  │",
                " └────┘",
            ]
        elif mood == "开心":
            return [
                "  ♪♪♪  ",
                " ┌────┐",
                " │ ^▽^ │",
                " │  U  │",
                " └────┘",
            ]
        elif mood == "饿":
            return [
                "      ",
                " ┌────┐",
                " │ ◕﹏◕│",
                " │  ∪  │",
                " └────┘",
            ]
        elif mood == "难过":
            return [
                "  ;_;  ",
                " ┌────┐",
                " │ ◕︿◕│",
                " │  ∩  │",
                " └────┘",
            ]
        elif mood == "累":
            return [
                "  ...  ",
                " ┌────┐",
                " │ ◕_◕│",
                " │  u  │",
                " └────┘",
            ]
        else:
            return [
                "      ",
                " ┌────┐",
                " │ ◕‿◕│",
                " │  U  │",
                " └────┘",
            ]

    def show_status(self):
        appearance = self.get_appearance()
        for line in appearance:
            print(line)

        mood = self.get_mood()
        status_icons = {
            "hunger": "█" * (self.hunger // 10) + "░" * (10 - self.hunger // 10),
            "happiness": "█" * (self.happiness // 10) + "░" * (10 - self.happiness // 10),
            "energy": "█" * (self.energy // 10) + "░" * (10 - self.energy // 10),
        }
        sleep_indicator = " 💤" if self.is_sleeping else ""
        print(f"\n{self.name}{sleep_indicator}  年龄:{self.age}  心情:{mood}")
        print(f"饱腹: {status_icons['hunger']} {self.hunger}/100")
        print(f"快乐: {status_icons['happiness']} {self.happiness}/100")
        print(f"精力: {status_icons['energy']} {self.energy}/100")

    def to_dict(self):
        return {
            "name": self.name,
            "hunger": self.hunger,
            "happiness": self.happiness,
            "energy": self.energy,
            "age": self.age,
            "is_sleeping": self.is_sleeping,
        }

    @classmethod
    def from_dict(cls, data):
        pet = cls(data["name"])
        pet.hunger = data["hunger"]
        pet.happiness = data["happiness"]
        pet.energy = data["energy"]
        pet.age = data["age"]
        pet.is_sleeping = data["is_sleeping"]
        return pet


def save_pet(pet):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(pet.to_dict(), f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"保存失败: {e}")


def load_pet():
    if not os.path.exists(SAVE_FILE):
        return None
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return Pet.from_dict(data)
    except Exception as e:
        print(f"读取存档失败: {e}")
        return None


def main():
    pet = load_pet()
    if pet is None:
        print("没有找到存档，创建新宠物")
        pet = Pet()

    def handle_exit(sig, frame):
        print("\n\n正在保存宠物状态...")
        save_pet(pet)
        print(f"{pet.name}已经存档，下次再见！")
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_exit)

    last_tick_time = time.time()
    tick_interval = 10  # 每10秒自动更新一次状态

    while True:
        os.system("cls" if os.name == "nt" else "clear")

        current_time = time.time()
        if current_time - last_tick_time >= tick_interval:
            pet.tick()
            last_tick_time = current_time

        pet.show_status()
        print("\n========== 菜单 ==========")
        print("1. 喂食")
        print("2. 玩耍")
        print("3. 睡觉/叫醒")
        print("4. 手动保存")
        print("5. 退出并保存")
        print("==========================")

        choice = input("\n请选择操作: ").strip()

        if choice == "1":
            pet.feed()
        elif choice == "2":
            pet.play()
        elif choice == "3":
            pet.sleep_toggle()
        elif choice == "4":
            save_pet(pet)
            print("保存成功！")
        elif choice == "5":
            save_pet(pet)
            print(f"{pet.name}已经存档，再见！")
            break
        else:
            print("无效输入，请输入1-5之间的数字")

        time.sleep(1.5)


if __name__ == "__main__":
    main()

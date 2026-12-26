import asyncio
import random
import discord
from discord import app_commands
from discord.ext import commands
from database import get_user_profile, save_data, GACHA_POOL, is_adult, is_child
from achievement import on_battle_win, on_battle_lose, check_boss_kill_achievements

# 🗡️ 装備マスタをインポート
from cogs.soubi import EQUIPMENT_MASTER

# 👹 【イベント専用ボス・マスター】（ガチャには一切出ない完全オリジナルボス）
# ※ ここにイベント専用のボスを自由に追加・編集してください。
EVENT_BOSS_MASTER = {
    "boss_aria": {
        "name": "アリア(仮面ライダーパロ)",
        "icon": "<:703_aria:1555165051839840346>",
        "element": "紫",
        "gender": "女",
        "atk_type": "物理",      # 物理 / 魔法
        "role": "アタッカー",   # アタッカー / ディフェンダー / トリックスター など
        "hp": 200,
        "atk": 100,
        "spd": 11,
        "rec": 5,
        "skill_name": "あああああっ！",
        "skill_pow": 200,
        "skill_type": "self_destruct", # physical / heal_all / attract_all / buff_all_atk など
        "skill_trigger": "after_turn_5",# chance / always / hp_below_50 / interval_3 など
        "skill_rate": 40
    },
    "boss_higurekou": {
        "name": "日暮考(プトティラコンボ)",
        "icon": "<:705_higurekou:1555165082999070833>",
        "element": "紫",
        "gender": "男",
        "atk_type": "物理",
        "role": "アタッカー",
        "hp": 340,
        "atk": 85,
        "spd": 24,
        "rec": 2,
        "skill_name": "ブラスティングフリーザ",
        "skill_pow": 100,
        "skill_type": "physical",
        "skill_trigger": "interval_3",
    },
    "boss_hatimitu": {
        "name": "蜂蜜酒",
        "icon": "",
        "element": "光",
        "gender": "？",
        "atk_type": "物理",
        "role": "サポーター",
        "hp": 240,
        "atk": 45,
        "spd": 1,
        "rec": 20,
        "skill_name": "ハイ飲んで！　飲んで！",
        "skill_pow": 100,
        "skill_type": "heal_all",
        "skill_trigger": "chance",
        "skill_rate": 50,
    },
    "boss_sinmeititi": {
        "name": "神明父(強化)",
        "icon": "<:602606_tatuya:1517868436951273513>",
        "element": "赤",
        "gender": "男",
        "atk_type": "物理",
        "role": "アタッカー",
        "hp": 500,
        "atk": 100,
        "spd": 45,
        "rec": 5,
        "skill_name": "黙人言聞奴背中刺死",
        "skill_pow": 100,
        "skill_type": "child_slayer",
        "skill_trigger": "chance",
        "skill_rate": 90,
    },
    "boss_kiiro": {
        "name": "黄色いなよなよおっさん",
        "icon": "",
        "element": "青",
        "gender": "男",
        "atk_type": "物理",
        "role": "アタッカー",
        "hp": 200,
        "atk": 10,
        "spd": 33,
        "rec": 20,
        "skill_name": "ひ〜！(悲鳴)",
        "skill_pow": 30,
        "skill_type": "multi_hit",
        "skill_trigger": "chance",
        "skill_rate": 30,
    },
    "boss_akakamiozi": {
        "name": "赤髪のおじさん",
        "icon": "<:512_nekohati:1539929415947911229>",
        "element": "赤",
        "gender": "男",
        "atk_type": "物理",
        "role": "アタッカー",
        "hp": 250,
        "atk": 30,
        "spd": 20,
        "rec": 3,
        "skill_name": "柊人くんは可愛いねぇ…",
        "skill_pow": 100,
        "skill_type": "self_heal",
        "skill_trigger": "chance",
        "skill_rate": 90,
    },
    "boss_BC": {
        "name": "赤くん(反転)",
        "icon": "",
        "element": "青",
        "gender": "男",
        "atk_type": "物理",
        "role": "アタッカー",
        "hp": 300,
        "atk": 150,
        "spd": 29,
        "rec": 4,
        "skill_name": "はいはい信仰信仰、っと",
        "skill_pow": 100,
        "skill_type": "multi_hit",
        "skill_trigger": "chance",
        "skill_rate": 30,
    },
    "boss_RC": {
        "name": "珊瑚くん(反転)",
        "icon": "",
        "element": "赤",
        "gender": "男",
        "atk_type": "物理",
        "role": "サポーター",
        "hp": 200,
        "atk": 10,
        "spd": 29,
        "rec": 15,
        "skill_name": "ほら、起きてよ",
        "skill_pow": 200,
        "skill_type": "conditional_support",
        "skill_trigger": "chance",
        "skill_rate": 70,
        "support_target": "赤くん(反転)", 
    },
    "boss_chiristmas": {
        "name": "クリスマスプレゼント",
        "icon": "",
        "element": "無",
        "gender": "？",
        "atk_type": "魔法",
        "role": "ディフェンダー",
        "hp": 1000,
        "atk": 50,
        "spd": 1,
        "rec": 35,
        "skill_name": "さぃっょスキル",
        # "skill_pow": 200,
        "skill_type": "shield",
        "skill_trigger": "chance",
        "skill_rate": 95,
    },
}

EVENT_CONFIG = {
    "name": "【12月イベント】クリスマスですよ",
    "single_mode": {
        "title": "【単体】ボコボコにしようね",
        "candidates": ["boss_kiiro"],
        "boss_level": 50,
        "hp_multiplier": 3.0,
        "atk_multiplier": 1.0,
        "reward_gold": (5000, 8000),
        "reward_rainbow": (2000, 3000),
        "reward_exp": (1800, 2500),
    },
    "single100_mode": {
        "title": "【単体】討伐しようね",
        "candidates": ["boss_chiristmas"],
        "boss_level": 100,
        "hp_multiplier": 3.0,
        "atk_multiplier": 1.0,
        "reward_gold": (8000, 12000),
        "reward_rainbow": (3000, 4500),
        "reward_exp": (2500, 3200),
    },
    "multi_mode": {
        "title": "【狂乱】サラがプレゼントを持ってきたよ。サラは君に喜んで欲しいんだ。サラにありがとうと言って。",
        "candidates": ["boss_kiiro", "boss_chiristmas"],
        "max_spawn": 3,
        "boss_level": 50,
        "hp_multiplier": 2.5,
        "atk_multiplier": 1.1,
        "reward_gold": (12000, 18000),
        "reward_rainbow": (4500, 6200),
        "reward_exp": (3200, 5200),
    }
}



def create_smooth_bar(ratio: float, length: int = 10) -> str:
    ratio = max(0.0, min(1.0, ratio))
    filled_length = int(length * ratio)
    if ratio > 0 and filled_length == 0:
        filled_length = 1
    filled_bar = "█" * filled_length
    empty_bar = "⬜︎" * (length - filled_length)
    return filled_bar + empty_bar


class Character:
    def __init__(self, data_dict: dict, is_boss: bool = False):
        self.data = data_dict
        self.raw_name = data_dict.get("raw_name") or data_dict.get("name", "謎の敵")
        self.name = data_dict.get("name", "謎の敵")

        master_data = next((c for c in GACHA_POOL if c["name"] == self.name), {})
        
        self.icon = data_dict.get("icon", "👤")
        self.element = data_dict.get("element", "無")
        self.gender = data_dict.get("gender", "不明")
        self.atk_type = data_dict.get("atk_type", "物理")
        self.role = data_dict.get("role", "アタッカー")
        
        self.level = data_dict.get("level", 1)
        self.max_hp = data_dict.get("max_hp", data_dict.get("hp", 100))
        self.hp = self.max_hp
        self.atk = data_dict.get("atk", 15)
        self.spd = data_dict.get("spd", 10)
        self.rec = data_dict.get("rec", 0)
        
        self.skill_name = data_dict.get("skill_name") or master_data.get("skill_name", "通常攻撃")
        self.skill_pow = data_dict.get("skill_pow") if "skill_pow" in data_dict else master_data.get("skill_pow", 1.0)
        self.skill_type = data_dict.get("skill_type") or master_data.get("skill_type", "normal")
        self.charm_target = data_dict.get("charm_target") or master_data.get("charm_target", "ALL")
        self.skill_trigger = data_dict.get("skill_trigger") or master_data.get("skill_trigger", "chance")
        self.skill_rate = data_dict.get("skill_rate") if "skill_rate" in data_dict else master_data.get("skill_rate", 35)
        self.support_target = data_dict.get("support_target") or master_data.get("support_target")
        self.heal_ratio = data_dict.get("heal_ratio") if "heal_ratio" in data_dict else master_data.get("heal_ratio")
        self.execute_rate = data_dict.get("execute_rate") if "execute_rate" in data_dict else master_data.get("execute_rate")
        self.execute_count = data_dict.get("execute_count") if "execute_count" in data_dict else master_data.get("execute_count")
        self.atk_multiplier = data_dict.get("atk_multiplier") if "atk_multiplier" in data_dict else master_data.get("atk_multiplier")
        self.atk_target = data_dict.get("atk_target") if "atk_target" in data_dict else master_data.get("atk_target")
        self.heal_amount = data_dict.get("heal_amount") if "heal_amount" in data_dict else master_data.get("heal_amount")

        self.is_boss = is_boss
        self.buffs = []

        # 🗡️ 装備品から p_hp (毎ターン回復量) と stun (スタン確率) をまとめて読み込み
        self.p_hp = 0
        self.stun = 0
        self.defense = 0 # 👈 防御力の初期値
        equip_name = data_dict.get("equip")
        if equip_name and equip_name in EQUIPMENT_MASTER:
            eq_data = EQUIPMENT_MASTER[equip_name]
            self.p_hp = eq_data.get("p_hp", 0)
            self.stun = eq_data.get("stun", 0)  # 装備マスター側の設定キー
            self.defense = data_dict.get("def", 0) + eq_data.get("def", 0)

    # 🛡️ ヘイト（狙われやすさ）を考慮したターゲット選択
    def select_target(self, candidates: list):
        """生存している対象から、ディフェンダーを優先して1体選ぶ"""
        if not candidates:
            return None

        # 重み付けリストの作成（ディフェンダーは確率6倍、その他は1）
        weights = []
        for target in candidates:
            if target.role in ["ディフェンダー", "defender"]:
                weights.append(6)
            else:
                weights.append(1)

        # 重みに基づいてランダム選択
        return random.choices(candidates, weights=weights, k=1)[0]

    def process_turn_start(self) -> str:
        """ターン開始時のリジェネ（装備による自動回復）処理"""
        if self.hp > 0 and self.p_hp > 0:
            if self.hp < self.max_hp:
                old_hp = self.hp
                self.hp = min(self.max_hp, self.hp + self.p_hp)
                healed = self.hp - old_hp
                return f"💚 **{self.name}** は装備効果で HP が **{healed}** 回復した！\n"
        return ""

    def check_revive_on_lethal(self) -> str:
        """HPが0以下になったとき、revive_on_lethal なら確率で踏みとどまり回復する"""
        if self.skill_type != "revive_on_lethal" or self.hp > 0:
            return ""

        rate = self.skill_rate if isinstance(self.skill_rate, (int, float)) else 0
        if random.randint(1, 100) > rate:
            return ""

        if self.heal_ratio is not None:
            heal_val = max(1, int(self.max_hp * float(self.heal_ratio)))
        elif self.heal_amount is not None:
            heal_val = max(1, int(self.heal_amount))
        else:
            heal_val = max(1, int(self.max_hp / 3))

        self.hp = min(self.max_hp, heal_val)
        return f"\n✨ {self.icon} **{self.name}** のスキル【{self.skill_name}】発動！ 倒れそうになったが踏ん張ってHPを **{heal_val}** 回復した！"

    def get_effective_atk(self) -> int:
        # 1. キャラ自身の基本攻撃力
        base_atk = self.atk 
        
        # 2. 装備品の固定値ATKを加算する処理
        equip_atk = 0
        equip_name = self.data.get("equip")
        if equip_name and equip_name in EQUIPMENT_MASTER:
            eq_data = EQUIPMENT_MASTER[equip_name]
            equip_atk = eq_data.get("atk", 0) # 装備のatk（例: 60など）を取得

        # 3. ベスト装備による20%アップの判定
        best_equip = self.data.get("best_equip")
        is_best = False
        if equip_name:
            if isinstance(best_equip, list):
                is_best = equip_name in best_equip
            elif isinstance(best_equip, dict):
                is_best = (equip_name == best_equip.get("name"))
            else:
                is_best = (equip_name == best_equip)

        # 4. 「(基本攻撃力 + 装備攻撃力)」をベースにして計算
        combined_atk = base_atk + equip_atk
        
        atk_multiplier = 1.0
        if is_best:
            atk_multiplier += 0.20 # ベスト装備ならさらに +20%

        # 戦闘中のバフ（攻撃力アップスキルなど）の計算
        for buff in self.buffs:
            if buff.get("type") == "atk_up":
                atk_multiplier += buff.get("value", 0.0)

        # 最終的な実効攻撃力を整数で返す
        return int(combined_atk * atk_multiplier)

    def should_use_skill(self, current_turn: int) -> bool:
        trigger = self.skill_trigger
        if trigger == "always":
            return True
        elif trigger == "first_turn":
            if current_turn == 1:
                return random.randint(1, 100) <= self.skill_rate
            return False
        elif trigger == "hp_below_50":
            if (self.hp / self.max_hp) <= 0.5:
                return random.randint(1, 100) <= self.skill_rate
            return False
        elif trigger == "interval_3":
            if current_turn % 3 == 0:
                return random.randint(1, 100) <= self.skill_rate
            return False
        elif trigger == "after_turn_5":
            if current_turn >= 5:
                return random.randint(1, 100) <= self.skill_rate
            return False
        else:
            return random.randint(1, 100) <= self.skill_rate

    def action(self, target, party, current_turn: int, target_state: dict = None, all_states: dict = None) -> str:
        type_icon = "⚔️" if self.atk_type == "物理" else "🔮"
        current_atk = self.get_effective_atk()

        if target and target.skill_type == "shield":
            if random.randint(1, 100) <= target.skill_rate:
                return f"⚔️ {self.icon} **{self.name}** の攻撃！ → ✨ **{target.name}** はスキル【{target.skill_name}】でひらりと攻撃を受け流した！（ダメージ: 0）"

        if self.should_use_skill(current_turn):
                
            # 1. 味方全体回復
            if self.skill_type == "heal_all":
                healed_names = []
                for p in party:
                    if p.hp > 0:
                        p.hp = min(p.max_hp, p.hp + int(p.max_hp * 0.5))
                        healed_names.append(p.name)
                if healed_names:
                    return f"✨ {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{', '.join(healed_names)}** のHPが回復した！"
                return f"✨ {self.icon} **{self.name}** のスキル【{self.skill_name}】！ しかし効果がなかった！"

            # 2. 攻撃力上昇バフ（自分＋味方グループ全体に付与）
            elif self.skill_type == "buff_all_atk":
                boost_rate = float(self.skill_pow) if isinstance(self.skill_pow, (int, float)) else 0.20
                buffed_names = []
                for member in party:
                    if member.hp > 0:
                        member.buffs.append({"type": "atk_up", "value": boost_rate, "duration": 4})
                        buffed_names.append(member.name)
                        
                percent = int(boost_rate * 100)
                return f"🔥 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{', '.join(buffed_names)}** の攻撃力が3ターンの間 **{percent}%** アップ！"

            # 3. 敵全体を1ターン行動不能にする（attract_all）
            elif self.skill_type == "attract_all":
                turns = int(self.skill_pow) if isinstance(self.skill_pow, (int, float)) else 1
                stunned_names = []
                if all_states:
                    for unit, state in all_states.items():
                        # 自分と同じパーティ(味方)ではなく、かつ生存している敵ユニットに付与
                        if unit not in party and unit.hp > 0:
                            state["stun"] = turns
                            stunned_names.append(unit.name)
                
                if stunned_names:
                    return f"👀 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{', '.join(stunned_names)}** は全員目を奪われて **{turns}ターン行動不能** になった！"
                return f"👀 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ しかし誰も注目しなかった…"

            # 💖 10. 敵全体を魅了（charm_all）
            elif self.skill_type == "charm_all":
                charm_turns = int(self.skill_pow) if isinstance(self.skill_pow, (int, float)) else 3
                charm_turns = max(1, charm_turns)
                charmed_names = []

                # 敵チームの生存者全員に対して魅了判定
                if all_states:
                    for unit, state in all_states.items():
                        # 自分と同じパーティ（味方）ではなく、かつ生存しているユニットを対象にする
                        if unit not in party and unit.hp > 0:
                            # 性別チェック（ALL、またはターゲットの性別が一致する場合）
                            if self.charm_target == "ALL" or unit.gender == self.charm_target:
                                state["charm"] = charm_turns
                                charmed_names.append(unit.name)

                if charmed_names:
                    return f"💖 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{', '.join(charmed_names)}** は魅了されて **{charm_turns}ターン行動不能** になった！"
                return f"💖 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ しかし誰も魅了されなかった……"
                

            # 💥 全体回復 ＋ 確率で敵をまとめて撃破 (heal_and_execute)
            elif self.skill_type == "heal_and_execute":
                # キャラごとの設定値を取得（未設定時は 40% / 40% / 1体 をデフォルトにする）
                heal_ratio = self.heal_ratio if self.heal_ratio is not None else 0.40
                execute_rate = self.execute_rate if self.execute_rate is not None else 40
                execute_count = max(1, int(self.execute_count if self.execute_count is not None else 1))

                heal_percent_label = int(round(heal_ratio * 100))

                # 1. 生きている味方全員の最大HPの heal_ratio 分を回復
                alive_allies = [p for p in party if p.hp > 0]
                healed_texts = []
                for ally in alive_allies:
                    old_hp = ally.hp
                    heal_val = max(1, int(ally.max_hp * heal_ratio))
                    ally.hp = min(ally.max_hp, ally.hp + heal_val)
                    actual_healed = ally.hp - old_hp
                    healed_texts.append(f"{ally.name}(+{actual_healed})")

                heal_summary = "、".join(healed_texts) if healed_texts else "対象なし"

                # 2. 生きている敵ユニットを all_states から取得し、まとめて確率抽選して撃破
                alive_enemies = []
                if all_states:
                    alive_enemies = [
                        unit for unit in all_states.keys()
                        if unit not in party and unit.hp > 0
                    ]

                ko_targets = []
                if alive_enemies and random.randint(1, 100) <= execute_rate:
                    pick_count = min(execute_count, len(alive_enemies))
                    candidates = random.sample(alive_enemies, k=pick_count)
                    for ko_unit in candidates:
                        ko_unit.hp = 0
                        ko_targets.append(ko_unit.name)

                if ko_targets:
                    ko_names_str = "、".join(f"**{name}**" for name in ko_targets)
                    ko_text = f"\n💀 さらに {ko_names_str} を一撃で倒した！"
                else:
                    ko_text = "\n✨ 追撃の撃破は不発に終わった……"

                return (
                    f"💚 {self.icon} **{self.name}** のスキル【{self.skill_name}】！\n"
                    f"味方全員のHPを{heal_percent_label}%回復した！（{heal_summary}）"
                    f"{ko_text}"
                )
            # --- ここから下は単体対象スキルなので、ターゲット不在なら中断 ---
            elif not target:
                return f"❓ {self.icon} **{self.name}** は攻撃しようとしたが、対象がいなかった！"
                
            # 🛡️ シールド（次の被弾を無効化 / ターン中ガード）
            elif self.skill_type == "shield":
                if all_states and self in all_states:
                    all_states[self]["shield"] = True
                return f"🛡️ {self.icon} **{self.name}** はスキル【{self.skill_name}】で守りを固めた！"
                if target_state and target_state.get("shield"):
                    target_state["shield"] = False
                return f"⚔️ {self.icon} **{self.name}** の攻撃！ → 🛡️ **{target.name}** は【{target.skill_name}】で防ぎきった！（ダメージ: 0）"
                
            # 4. 物理単体攻撃
            elif self.skill_type == "physical":
                base_dmg = int(self.skill_pow + (current_atk * 0.5))
                defense_val = getattr(target, "defense", 0)
                dmg = max(1, base_dmg - defense_val)
                target.hp = max(0, target.hp - dmg)
                return f"💥 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{target.name}** に **{dmg}** ダメージ！"
            
            # 4-2. 物理・子供特効攻撃（Physical派生）
            elif self.skill_type in ["child_slayer", "physical_child_slayer"]:
                base_dmg = int(self.skill_pow + (current_atk * 0.5))
                defense_val = getattr(target, "defense", 0)
                
                # 相手が子供（大人ではない）の場合ダメージ2倍
                if is_child(target.name):
                    dmg = max(1, int(base_dmg * 2.0) - defense_val)
                    target.hp = max(0, target.hp - dmg)
                    return f"💥 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **子供特効**が発動！ **{target.name}** に **{dmg}** の大ダメージ！（2倍）"
                else:
                    dmg = max(1, base_dmg - defense_val)
                    target.hp = max(0, target.hp - dmg)
                    return f"💥 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{target.name}** に **{dmg}** ダメージ！"
            
            # 5. スタン
            elif self.skill_type == "stun":
                if target_state is not None:
                    target_state["stun"] = 2
                return f"🌀 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{target.name}** は動揺して **2ターン行動不能** になった！"

           # 6. チャーム（魅了）
            elif self.skill_type == "charm":
                charm_turns = int(self.skill_pow) if isinstance(self.skill_pow, (int, float)) else 3
                charm_turns = max(1, charm_turns)

                if self.charm_target == "ALL" or target.gender == self.charm_target:
                    if target_state is not None:
                        target_state["charm"] = charm_turns
                    return f"💖 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{target.name}** は魅了されて **{charm_turns}ターン行動不能** になった！"
                else:
                    return f"💖 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ しかし **{target.name}** には効かなかった！"

            # 7. 3連続攻撃 (multi_hit)
            elif self.skill_type == "multi_hit":
                hits = 3
                hit_damages = []
                total_dmg = 0
                pow_val = float(self.skill_pow) if isinstance(self.skill_pow, (int, float)) else 0.5
                defense_val = getattr(target, "defense", 0)

                for _ in range(hits):
                    base_dmg = current_atk * pow_val if pow_val < 1.0 else (current_atk * 0.5) + (pow_val / 3)
                    # 連続攻撃の各ヒットごとに防御力を少しずつ分散して引くか、最後にまとめて引くなど調整可能ですが、シンプルに各ヒットから防御力の1/3を引く形にすることもできます
                    hit_def = max(0, defense_val // hits)
                    dmg = int(base_dmg + random.randint(-1, 2)) - hit_def
                    dmg = max(1, dmg)
                    hit_damages.append(str(dmg))
                    total_dmg += dmg
                
                target.hp = max(0, target.hp - total_dmg)
                hits_str = ", ".join(hit_damages)
                return f"⚡ {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{target.name}** に **3連続攻撃**（{hits_str}）！ **合計 {total_dmg} ダメージ**！"

            # 💣 自爆スキル（self_destruct）
            elif self.skill_type == "self_destruct":
                dmg = int(self.skill_pow)
                dmg = max(1, dmg)
                
                target.hp = max(0, target.hp - dmg)
                self.hp = 0  # 自身を戦闘不能にする
                self.is_self_destructed = True

                return (
                    f"💥 {self.icon} **{self.name}** のスキル【{self.skill_name}】！\n"
                    f"**{self.name}** は大爆発を起こし、**{target.name}** に **{dmg}** の超絶ダメージを与えて自滅した！"
                )

            # 8. 注目を惹く（敵1体を行動不能にする）
            elif self.skill_type == "attract":
                turns = int(self.skill_pow) if isinstance(self.skill_pow, (int, float)) else 1
                if target_state is not None:
                    target_state["stun"] = turns
                return f"👀 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{target.name}** は目を奪われて **{turns}ターン行動不能** になった！"

            # 🎯 条件分岐サポート・回復スキル (conditional_support)
            elif self.skill_type == "conditional_support":
                # 設定から「特定の人物の名前」や「回復量」「確率」などを取得する想定
                target_char_name = self.support_target or "特定のキャラ名"
                heal_amount = int(self.skill_pow) if isinstance(self.skill_pow, (int, float)) else 50
                support_rate = int(self.skill_rate) if self.skill_rate else 100

                # パーティ内に特定の人物が存在するか探す（raw_name または name で一致確認）
                target_member = next((p for p in party if p.raw_name == target_char_name or p.name == target_char_name), None)

                if target_member:
                    # 1. 特定の人物が倒れている場合（復活処理）
                    if target_member.hp <= 0:
                        revive_hp = int(target_member.max_hp * 0.40) # HP40%で復活
                        target_member.hp = max(1, revive_hp)
                        return f"🌟 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ 倒れていた **{target_member.name}** を見つけ、HP **{target_member.hp}** で蘇生させた！"
                    
                    # 2. 特定の人物が生きている場合（確率で特定数量回復）
                    else:
                        if random.randint(1, 100) <= support_rate:
                            old_hp = target_member.hp
                            target_member.hp = min(target_member.max_hp, target_member.hp + heal_amount)
                            healed = target_member.hp - old_hp
                            return f"💚 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{target_member.name}** のHPを **{healed}** 回復した！"
                        else:
                            return f"✨ {self.icon} **{self.name}** のスキル【{self.skill_name}】！ しかし今回はタイミングが合わなかった……"
                
                # 3. 特定の人物がパーティ内に編成されていない場合（ランダムな味方HP25回復）
                else:
                    alive_party = [p for p in party if p.hp > 0]
                    if alive_party:
                        rand_target = random.choice(alive_party)
                        old_hp = rand_target.hp
                        rand_target.hp = min(rand_target.max_hp, rand_target.hp + 25)
                        healed = rand_target.hp - old_hp
                        return f"💫 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ （対象が不在のため） **{rand_target.name}** のHPを **{healed}** 回復した！"
                    else:
                        return f"✨ {self.icon} **{self.name}** のスキル【{self.skill_name}】！ しかし効果がなかった！"
                    
            # 💚 自己回復スキル（self_heal）
            elif self.skill_type == "self_heal":
                # skill_pow が 0.5 のように比率なら最大HPの割合回復、100等の数値なら固定回復
                if isinstance(self.skill_pow, float) and self.skill_pow <= 1.0:
                    heal_amount = int(self.max_hp * self.skill_pow)
                else:
                    heal_amount = int(self.skill_pow) if isinstance(self.skill_pow, (int, float)) else 50
                
                old_hp = self.hp
                self.hp = min(self.max_hp, self.hp + heal_amount)
                actual_healed = self.hp - old_hp
                
                return f"💚 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ 自分のHPを **{actual_healed}** 回復した！（残HP: {self.hp}/{self.max_hp}）"

            # ⚔️ 対象にATKの指定倍率で攻撃 (scaled_attack)
            elif self.skill_type == "scaled_attack":
                raw_mult = self.atk_multiplier
                if raw_mult is None:
                    raw_mult = self.skill_pow if isinstance(self.skill_pow, (int, float)) else 1.0
                multiplier = float(raw_mult)

                alive_enemies = []
                if all_states:
                    alive_enemies = [
                        unit for unit in all_states.keys()
                        if unit not in party and unit.hp > 0
                    ]

                # 範囲指定（敵全体）の場合
                if self.atk_target in ["ALL", "全体"]:
                    if not alive_enemies:
                        return f"💨 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ 攻撃できる敵がいなくて不発に終わった……"

                    hit_logs = []
                    for enemy_unit in alive_enemies:
                        raw_dmg = int(current_atk * multiplier)
                        defense_val = getattr(enemy_unit, "defense", 0)
                        dmg = max(1, raw_dmg - defense_val)
                        enemy_unit.hp = max(0, enemy_unit.hp - dmg)
                        hit_logs.append(f"**{enemy_unit.name}** に **{dmg}** ダメージ")

                    return (
                        f"{type_icon} {self.icon} **{self.name}** のスキル【{self.skill_name}】！\n"
                        f"敵全体にATKの **{multiplier:g}** 倍攻撃！（{' / '.join(hit_logs)}）"
                    )

                # 名前 / 性別 / 属性 / 攻撃タイプ / 大人・子供 での狙い撃ち
                if self.atk_target:
                    def _matches_target(u):
                        u_raw = getattr(u, "raw_name", u.name)
                        if self.atk_target in [u.name, u_raw]:
                            return True
                        if self.atk_target == getattr(u, "gender", None):
                            return True
                        if self.atk_target == getattr(u, "element", None):
                            return True
                        if self.atk_target == getattr(u, "atk_type", None):
                            return True
                        if self.atk_target == "大人":
                            return is_adult(u_raw)
                        if self.atk_target == "子供":
                            return is_child(u_raw)
                        return False

                    matched = [u for u in alive_enemies if _matches_target(u)]
                    if not matched:
                        return (
                            f"💨 {self.icon} **{self.name}** のスキル【{self.skill_name}】！\n"
                            f"対象（{self.atk_target}）がいなくて不発に終わった……"
                        )
                    attack_target = random.choice(matched)
                else:
                    attack_target = target

                if not attack_target:
                    return f"💨 {self.icon} **{self.name}** のスキル【{self.skill_name}】！ 対象がいなくて不発に終わった……"

                raw_dmg = int(current_atk * multiplier)
                defense_val = getattr(attack_target, "defense", 0)
                dmg = max(1, raw_dmg - defense_val)
                attack_target.hp = max(0, attack_target.hp - dmg)

                return (
                    f"{type_icon} {self.icon} **{self.name}** のスキル【{self.skill_name}】！\n"
                    f"**{attack_target.name}** にATKの **{multiplier:g}** 倍で **{dmg}** ダメージ！"
                )
                
            # 9. その他のデフォルトスキル
            else:
                pow_val = float(self.skill_pow) if isinstance(self.skill_pow, (int, float)) else 15.0
                base_dmg = int(pow_val + current_atk + random.randint(-3, 3))
                defense_val = getattr(target, "defense", 0)
                dmg = max(1, base_dmg - defense_val)
                target.hp = max(0, target.hp - dmg)
                return f"✨ {self.icon} **{self.name}** のスキル【{self.skill_name}】！ **{target.name}** に **{dmg}** ダメージ！"

        # 通常攻撃
        else:
            if not target:
                return f"❓ {self.icon} **{self.name}** は攻撃しようとしたが、対象がいなかった！"
            
            raw_dmg = current_atk + random.randint(-2, 2)
            defense_val = getattr(target, "defense", 0)
            dmg = max(1, raw_dmg - defense_val)
            target.hp = max(0, target.hp - dmg)

            # 🌀 装備によるスタン判定
            stun_msg = ""
            if self.stun > 0 and target_state is not None and random.randint(1, 100) <= self.stun:
                target_state["stun"] = 2
                stun_msg = f" ＆ 🌀 **{target.name}** は装備の衝撃で **2ターン行動不能** になった！"
                
            return f"{type_icon} {self.icon} **{self.name}** の{self.atk_type}攻撃！ **{target.name}** に **{dmg}** ダメージ！{stun_msg}"
            
class EventModeSelectView(discord.ui.View):
    def __init__(self, user_id: int):
        super().__init__(timeout=60)
        self.user_id = user_id

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ 他のプレイヤーの選択パネルです。", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="👤 1体モード（ランダム1体）", style=discord.ButtonStyle.primary, custom_id="mode_single")
    async def select_single(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.stop()
        await interaction.response.defer()
        await execute_battle(interaction, is_event=True, event_mode="single", target_message=interaction.message)

    @discord.ui.button(label="🔥 1体モード (Lv.100)", style=discord.ButtonStyle.secondary, custom_id="mode_single100")
    async def select_single100(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.stop()
        await interaction.response.defer()
        await execute_battle(interaction, is_event=True, event_mode="single100", target_message=interaction.message)

    @discord.ui.button(label="👹 強敵ラッシュ（最大3体）", style=discord.ButtonStyle.danger, custom_id="mode_multi")
    async def select_multi(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.stop()
        await interaction.response.defer()
        await execute_battle(interaction, is_event=True, event_mode="multi", target_message=interaction.message)


async def execute_battle(interaction: discord.Interaction, is_event: bool = False, event_mode: str = "single", target_message: discord.Message = None):
    u_data = get_user_profile(interaction.user.id)
    party = [Character(u_data["characters"][i]) for i in u_data["party_indices"] if i < len(u_data["characters"])]

    if not party:
        msg = "❌ パーティメンバーがセットされていません。`/party` で編成してください！"
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)
        return

    avg_level = sum(p.level for p in party) // len(party)
    enemies = []
    
    # 👹 敵の生成分岐
    if is_event:
        mode_config = EVENT_CONFIG.get(f"{event_mode}_mode", EVENT_CONFIG.get("single_mode"))
        target_keys = mode_config.get("candidates", [])

        candidate_masters = []
        for key in target_keys:
            if key in EVENT_BOSS_MASTER:
                # 1. イベント専用ボス定義に存在する場合
                candidate_masters.append(EVENT_BOSS_MASTER[key])
            else:
                # 2. ガチャプール（GACHA_POOL）から名前またはIDで検索
                gacha_char = next((c for c in GACHA_POOL if c.get("name") == key or c.get("id") == key), None)
                if gacha_char:
                    candidate_masters.append(gacha_char)

        # 万が一何も見つからなかった場合の安全策
        if not candidate_masters:
            candidate_masters = GACHA_POOL

        if event_mode in ["single", "single100"]:
            spawn_count = 1
        else:
            max_spawn = mode_config.get("max_spawn", 3)
            spawn_count = min(len(candidate_masters), max_spawn)

        # 修正： boss_candidates ではなく candidate_masters を指定
        selected_candidates = random.sample(candidate_masters, k=spawn_count)
        boss_lvl = mode_config.get("boss_level", 100)

        for i, candidate in enumerate(selected_candidates):
            calculated_hp = int((candidate.get("max_hp", candidate.get("hp", 100)) + (boss_lvl * 15)) * mode_config.get("hp_multiplier", 3.0))
            calculated_atk = int((candidate.get("atk", 15) + (boss_lvl * 3)) * mode_config.get("atk_multiplier", 1.0))

            boss_name_suffix = f"{chr(65+i)}" if selected_candidates.count(candidate) > 1 else ""

            boss_data = {
                "raw_name": candidate['name'],
                "name": f"【Lv.{boss_lvl}】{candidate['name']}{boss_name_suffix}",
                "icon": candidate.get("icon", "👹"),
                "element": candidate.get("element", "無"),
                "gender": candidate.get("gender", "？"),
                "atk_type": candidate.get("atk_type", random.choice(["物理", "魔法"])),
                "level": boss_lvl,
                "max_hp": calculated_hp,
                "hp": calculated_hp,
                "atk": calculated_atk,
                "spd": candidate.get("spd", 10),
                "rec": candidate.get("rec", 0),
                "skill_name": candidate.get("skill_name", "極大攻撃"),
                "skill_pow": candidate.get("skill_pow", 50),
                "skill_type": candidate.get("skill_type", "normal"),
                "charm_target": candidate.get("charm_target", "ALL"),
                "skill_trigger": candidate.get("skill_trigger", "chance"),
                "skill_rate": candidate.get("skill_rate", 35),
                "support_target": candidate.get("support_target"),
                "heal_ratio": candidate.get("heal_ratio"),
                "execute_rate": candidate.get("execute_rate"),
                "execute_count": candidate.get("execute_count"),
                "atk_multiplier": candidate.get("atk_multiplier"),
                "atk_target": candidate.get("atk_target"),
            }
            enemies.append(Character(boss_data, is_boss=True))

        title_name = mode_config.get("title", EVENT_CONFIG["name"])
        rewards = (mode_config["reward_gold"], mode_config["reward_rainbow"], mode_config["reward_exp"])
        enemy_multiplier = spawn_count

    else:
        if avg_level >= 90:
            enemy_count = 3
        elif avg_level >= 25:
            enemy_count = 2
        else:
            enemy_count = 1

        boss_lvl = max(1, avg_level)
        
        for i in range(enemy_count):
            enemy_name = "野生のモンスター" if enemy_count == 1 else f"野生のモンスター{chr(65+i)}"
            enemy_data = {
                "name": f"【Lv.{boss_lvl}】{enemy_name}",
                "icon": "👹",
                "element": "無",
                "gender": "？",
                "atk_type": random.choice(["物理", "魔法"]),
                "level": boss_lvl,
                "max_hp": 80 + (boss_lvl * 25),
                "hp": 80 + (boss_lvl * 25),
                "atk": 10 + (boss_lvl * 4),
                "spd": 10,
                "rec": 0,
                "skill_name": "なぎ払い",
                "skill_pow": 15 + (boss_lvl * 2),
                "skill_type": "normal",
                "skill_trigger": "chance",
                "skill_rate": 35
            }
            enemies.append(Character(enemy_data, is_boss=True))
            
        title_name = "通常クエスト"
        
        # 🎁 敵の体数に応じた報酬テーブルの設定（ゴールド, 虹の欠片, 経験値）
        if enemy_count == 3:
            rewards = ((3000, 6000), (150, 300), (2000, 3000))
        elif enemy_count == 2:
            rewards = ((1800, 4000), (90, 180), (1000, 2000))
        else:
            rewards = ((1000, 2000), (50, 100), (50, 100))

        enemy_multiplier = 1

    enemy_desc = ", ".join([f"**{e.name}**" for e in enemies])
    party_desc = ', '.join([f"**{p.name}** [{p.atk_type}] (Lv.{p.level})" for p in party])

    start_embed = discord.Embed(
        title=f"⚔️ {title_name} 開始！",
        description=f"立ちはだかる敵: {enemy_desc}\n出撃メンバー: {party_desc}",
        color=0xE74C3C if is_event else 0x3498DB,
    )

    if target_message:
        battle_msg = target_message
        await battle_msg.edit(content=None, embed=start_embed, view=None)
    else:
        await interaction.response.send_message(embed=start_embed)
        battle_msg = await interaction.original_response()

    turn = 1
    logs = []
    states = {unit: {"stun": 0, "charm": 0, "shield": False} for unit in party + enemies}

    # ------------------ バトル進行ループ ------------------
    while any(e.hp > 0 for e in enemies) and any(p.hp > 0 for p in party):
        await asyncio.sleep(1.8)
        turn_log = f"**--- ターン {turn} ---**\n"

        # 1. 味方のターン
        for p in party:
            if p.hp > 0 and any(e.hp > 0 for e in enemies):
                turn_log += p.process_turn_start()

                p_state = states[p]

                if p_state["stun"] > 0:
                    turn_log += f"💫 **{p.name}** は動けない！（残り {p_state['stun']} ターン）\n"
                    p_state["stun"] -= 1

                elif p_state["charm"] > 0:
                    turn_log += f"💖 **{p.name}** は魅了されてうっとりしている！（残り {p_state['charm']} ターン）\n"
                    p_state["charm"] -= 1

                else:
                    alive_enemies = [e for e in enemies if e.hp > 0]
                    target_enemy = p.select_target(alive_enemies)
                    t_state = states.get(target_enemy) if target_enemy else None
                    turn_log += p.action(target_enemy, party, turn, t_state, states) + "\n"
                    
                    for unit in party + enemies:
                        revive_msg = unit.check_revive_on_lethal()
                        if revive_msg:
                            turn_log += revive_msg + "\n"

        # 2. 敵のターン
        for enemy in enemies:
            if enemy.hp > 0 and any(p.hp > 0 for p in party):
                turn_log += enemy.process_turn_start()

                enemy_state = states[enemy]

                if enemy_state["stun"] > 0:
                    turn_log += f"💫 **{enemy.name}** は動けない！（残り {enemy_state['stun']} ターン）\n"
                    enemy_state["stun"] -= 1

                elif enemy_state["charm"] > 0:
                    turn_log += f"💖 **{enemy.name}** は魅了されてうっとりしている！（残り {enemy_state['charm']} ターン）\n"
                    enemy_state["charm"] -= 1

                else:
                    alive_party = [p for p in party if p.hp > 0]
                    if alive_party:
                        target_player = enemy.select_target(alive_party)
                        t_state = states.get(target_player) if target_player else None
                        turn_log += enemy.action(target_player, enemies, turn, t_state, states) + "\n"
                        
                        for unit in party + enemies:
                            revive_msg = unit.check_revive_on_lethal()
                            if revive_msg:
                                turn_log += revive_msg + "\n"

        # バフ減衰処理
        all_units = party + enemies
        for unit in all_units:
            active_buffs = []
            for buff in unit.buffs:
                buff["duration"] -= 1
                if buff["duration"] > 0:
                    active_buffs.append(buff)
                else:
                    turn_log += f"⌛ **{unit.name}** の攻撃力アップ効果が切れた。\n"
            unit.buffs = active_buffs
        
        logs.append(turn_log)
        if len(logs) > 2:
            logs.pop(0)

        status_text = "\n"
        for enemy in enemies:
            enemy_bar = create_smooth_bar(enemy.hp / enemy.max_hp)
            status_text += f"{enemy.icon} **{enemy.name}**: HP {enemy.hp}/{enemy.max_hp} {enemy_bar}\n"

        status_text += "-------------------\n"

        for p in party:
            p_bar = create_smooth_bar(p.hp / p.max_hp)
            status_text += f"{p.icon} **{p.name}**: HP {p.hp}/{p.max_hp} {p_bar}\n"

        new_embed = discord.Embed(
            title=f"⚔️ バトル進行中... (ターン {turn})",
            description="\n".join(logs) + status_text,
            color=0xFF9900,
        )
        await battle_msg.edit(embed=new_embed)
        turn += 1

    await asyncio.sleep(1.0)
    
    # ------------------ 勝敗判定 ------------------
    if all(e.hp <= 0 for e in enemies):
        (g_min, g_max), (r_min, r_max), (e_min, e_max) = rewards
        gold_gained = random.randint(g_min, g_max) * enemy_multiplier
        rainbow_gained = random.randint(r_min, r_max) * enemy_multiplier
        exp_gained = random.randint(e_min, e_max) * enemy_multiplier

        u_data["gold"] = u_data.get("gold", 0) + gold_gained
        user_items = u_data.setdefault("items", {})
        user_items["虹の欠片"] = user_items.get("虹の欠片", 0) + rainbow_gained

        await on_battle_win(interaction, u_data)

        # 👑 イベント戦かつ勝利した場合、撃破したボスの実績チェックを実行
        if is_event:
            # 自爆せずに（プレイヤーに倒されて）死亡したボスだけを抽出
            defeated_names = [
                e.raw_name for e in enemies 
                if not getattr(e, "is_self_destructed", False)
            ]
            
            # 自爆以外の撃破ボスが存在する場合のみ実績チェックを実行
            if defeated_names:
                current_party_names = [p.raw_name for p in party]
                await check_boss_kill_achievements(interaction, defeated_names, current_party_names)

        MAX_LEVEL = 99
        lvl_up_msgs = []
        for p in party:
            c_data = p.data

            if c_data.get("level", 1) >= MAX_LEVEL:
                continue

            c_data["exp"] = c_data.get("exp", 0) + exp_gained
            leveled_up = False

            for _ in range(100):
                if c_data.get("level", 1) >= MAX_LEVEL:
                    c_data["exp"] = 0
                    break

                next_exp = c_data.get("level", 1) * 100
                if c_data["exp"] >= next_exp:
                    c_data["exp"] -= next_exp
                    c_data["level"] = c_data.get("level", 1) + 1
                    c_data["max_hp"] = c_data.get("max_hp", c_data.get("hp", 100)) + 8
                    c_data["hp"] = c_data["max_hp"]
                    c_data["atk"] = c_data.get("atk", 15) + 3
                    leveled_up = True
                else:
                    break

            if leveled_up:
                lvl_up_msgs.append(f"🎉 **{c_data['name']}** (Lv.{c_data['level']} にUP!)")

        save_data()
        lvl_str = "\n" + "\n".join(lvl_up_msgs) if lvl_up_msgs else ""
        bonus_str = f" (敵{enemy_multiplier}体討伐ボーナス!)" if enemy_multiplier > 1 else ""

        result_embed = discord.Embed(
            title="🎉 VICTORY!",
            description=(
                f"敵を全滅させた！{bonus_str}\n\n"
                f"💰 **獲得金**: {gold_gained} G\n"
                f"💎 **獲得虹の欠片**: {rainbow_gained} 個\n"
                f"✨ **獲得経験値**: 出撃メンバー全員に {exp_gained} EXP"
                f"{lvl_str}"
            ),
            color=0x00FF00,
        )

    else:
        await on_battle_lose(interaction, u_data)
        save_data()

        result_embed = discord.Embed(
            title="💀 GAME OVER...",
            description="全滅してしまった...",
            color=0xFF0000,
        )
        
    await asyncio.sleep(0.5)
    await interaction.channel.send(embed=result_embed)


class BattleCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="battle", description="通常のクエストバトルを行います（味方のレベルに合わせた敵が出現）")
    async def battle(self, interaction: discord.Interaction):
        await execute_battle(interaction, is_event=False)

    @app_commands.command(name="battle_event", description="【特別イベント】強力なボスに挑みます！")
    async def event_battle_cmd(self, interaction: discord.Interaction):
        view = EventModeSelectView(user_id=interaction.user.id)
        embed = discord.Embed(
            title=f"🎪 {EVENT_CONFIG['name']}",
            description="挑む難易度（モード）を選択してください！",
            color=0xE74C3C
        )
        await interaction.response.send_message(embed=embed, view=view)


async def setup(bot):
    await bot.add_cog(BattleCog(bot))

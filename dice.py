import random
import discord
from discord import app_commands
from discord.ext import commands

# --------------------------------------------------
# 1. Aグループ（または特定機能）を使用できるユーザーIDのリスト
# --------------------------------------------------
ALLOWED_USER_IDS = [
    837631984280666162, 1221666245070557237 # あなたのDiscordユーザーIDなどを指定
]

# --------------------------------------------------
# 2. グループごとの絵文字リストを定義
# --------------------------------------------------
EMOJI_GROUPS = {
    "A": [
        "<:6002_sara:1576825142678388777>", 
        "<:6005_reo:1576825025644986378>", "<:6011_aria:1576825072960675890>",
        "<:6006_roi:1576825098902573186>", "<:6009_siita:1553375376695103528>",
        "<:6001_aries:1526102127275937843>", "<:6012_noah:1553375425550483516>",
        "<:6007_il:1526100165805477959>", "<:6008_surp:1476546452153962586>",
        "<:6010_rico:1553375284730789948>", "<:6003_jemini:1553375216393261176>",
    ],
    "呪福": [
        "<:602505_kanata:1507520855150694451>", 
        "<:602506_retyan:1476555773390618746>", "<:602506_siera:1524716095867719750>",
        "<:602507_natume:1476555750858817536>", "<:602508_sudou:1524029760492142592>",
        "<:602509_touwata:1524029854708662272>", "<:602510_mioso:1524318902484729917>",
        "<:602511_branch:1476555662438699089>", "<:602601_sango:1524029917279555737>",
        "<a:602512_nisitani:1566820799304699924>",
        "<:602602_orihara:1476550258627444747>", "<:602605_teru:1507520727404773386>",
        "<:602606_tatuya:1517868436951273513>", 
        "<:602607_akane:1526163756311384074>", "<:602607_sennya:1526163946669871134>",
        "<:602609_sky:1549355063787659304>", "<:602609_turuyasora:1549595028555304990>",
        "<:602610_J:1563503860360675339>",
    ],
    "断罪": [
        "<:602512_rindouren:1476548499662442516>", "<:6005_reo:1576822154870267934>",
        "<:602604_reon:1490921486956101813>", "<:602606_runa:1502879605973848185>",
        "<:602611_cetus:1563503936734761031>", "<:602611_ria:1563503728911188079>",
        "<:602611_rindoutaku:1563504993171017818>", "<a:602611_rindouren:1566820885074288660>",
    ],
    "他": [
        "<:602606_momohane:1524369070533902336>", "<:602606_haruka:1524716192802017363>",
        "<:602606_mukuro:1524319005006106624>",
        "<:6_azusa:1539200373473026088>", "<:6_commonrue:1538181356889182338>", 
        "<:6_ryou:1539200604411400302>", "<:6_tooru:1539200520550359050>",
        "<a:6_syuuya:1566820968683405404>", "<a:6_phenakite:1566820928338268303>",
        "<a:6_sylvester:1566821021506338998>",
    ],
    "卓": [
        "<:501_kuuya:1539928885741887519>", "<:502_rikuto:1539928930897756202>",
        "<:503_yui:1539928974405148692>", "<:504_hibiki:1539929024758030336>",
        "<:505_siiyakei:1539929071171928065>", "<:506_asuka:1539929114981441586>",
        "<:507_sasayaai:1539929171432837160>", "<:508_kagura:1539929217146298498>",
        "<:509_haru:1539929279687827486>", "<:510_kazuki:1539929323996184596>",
        "<:511_mai:1539929373245837424>", "<:512_nekohati:1539929415947911229>",
        "<:6_syuuto:1476538895968768000>", "<:6_marin:1476539399188648016>",
    ],
    "施設っ子": [
        "<:6_01_azu:1539928762685067304>",
        "<:6_11_mikan:1539927243491385375>", "<:6_12_zyun:1539927383237197852>",
        "<:6_13_yuu:1539927834997297152>", "<:6_14_ryou:1539927945806880788>",
        "<:6_15_sumire:1539928046277230622>", "<:6_16_kaoru:1539927993990778965>",
        "<:6_21_akane:1539928113650339932>", "<:6_22_ryuuzi:1539928158835318816>",
        "<:6_23_kaede:1539928233359704165>", "<:6_24_aya:1539928291354476554>",
        "<:6_25_eita:1539928339408756787>", "<:6_26_nao:1539928387475210290>",
        "<:6_31_ai:1539928429430968323>", "<:6_32_genya:1539928472787623987>",
        "<:6_41_kazu:1539928513098948610>", "<:6_42_hiro:1539928554819813456>",
        "<:6_43_karen:1539928597811167392>", "<:6_44_satoru:1539928640685608971>",
        "<:6_45_touma:1539928683010064514>", "<:6_46_asahi:1539928722931585054>",
    ],
    "にょた組": [
        "<:602602_orihara:1476550258627444747>",
        "<:6006_roi:1576825098902573186>", "<:6005_reo:1576825025644986378>",
        "<:6001_aries:1526102127275937843>", "<:6008_surp:1476546452153962586>",
        "<:602505_kanata:1507520855150694451>", "<:602509_touwata:1524029854708662272>",
        "<:602511_branch:1476555662438699089>", "<:602601_sango:1524029917279555737>",
        "<:602606_tatuya:1517868436951273513>"
    ],
    "男": [
        "<:6002_sara:1491351595290722314>", "<:6005_reo:1476541458797559849>",
        "<:6006_roi:1476541556227047504>",
        "<:602505_kanata:1507520855150694451>", "<:602508_sudou:1524029760492142592>",
        "<:602509_touwata:1524029854708662272>", "<:602511_branch:1476555662438699089>",
        "<:602512_rindouren:1476548499662442516>", "<:602601_sango:1524029917279555737>",
        "<:602602_orihara:1476550258627444747>", "<:602604_reon:1490921486956101813>",
        "<:602605_teru:1507520727404773386>", "<:602606_tatuya:1517868436951273513>", 
        "<:602607_sennya:1526163946669871134>", "<:602609_sky:1549355063787659304>", 
        "<:602611_cetus:1563503936734761031>", "<:602611_rindoutaku:1563504993171017818>",
        "<:602610_J:1563503860360675339>",
        "<:6_commonrue:1538181356889182338>", "<:6_ryou:1539200604411400302>", 
        "<:6_syuuto:1476538895968768000>", "<:6_tooru:1539200520550359050>",
        "<a:6_syuuya:1566820968683405404>", "<a:6_phenakite:1566820928338268303>",
        "<a:602611_rindouren:1566820885074288660>", "<a:6_sylvester:1566821021506338998>",
    ],
    "女": [
        "<:6011_aria:1576822343672664125>",
        "<:602506_siera:1524716095867719750>", "<:602510_mioso:1524318902484729917>",
        "<:602606_runa:1502879605973848185>", "<:602607_akane:1526163756311384074>",
        "<:602611_ria:1563503728911188079>",
        "<:6_azusa:1539200373473026088>", "<:6_marin:1476539399188648016>",
    ],
    "ウマ娘パロ": [
        "<:602506_retyan:1476555773390618746>", "<:602506_siera:1524716095867719750>",
        "<:6_marin:1476539399188648016>", "<:602505_kanata:1507520855150694451>",
        "<:602507_natume:1476555750858817536>", 
        "<:6005_reo:1476541458797559849>", "<:6011_aria:1476541480523927654>",
        "<:6006_roi:1476541556227047504>", "<:602511_branch:1476555662438699089>", 
        "🦇", "<:6002_sara:1491351595290722314>",
        "<:602601_sango:1524029917279555737>", "<:602512_rindouren:1476548499662442516>",
        "<:602606_mukuro:1524319005006106624>", "<:6008_surp:1476546452153962586>",
        "<:6007_il:1526100165805477959>", "<:602607_sennya:1526163946669871134>",
        "<:602606_tatuya:1517868436951273513>",
    ],
    "仮面ライダーパロ": [
        "<:705_higurekou:1555165082999070833>", "<:707_siera:1558625920447942746>",
        "<:704_reo:1555165068927311882>", "<:703_aria:1555165051839840346>",
        "<:602508_sudou:1524029760492142592>", "<:602505_kanata:1507520855150694451>",
        "<:602511_branch:1476555662438699089>", "<:602601_sango:1524029917279555737>",
        "<:602602_orihara:1476550258627444747>", "<:6_marin:1476539399188648016>",
        "<:602609_sky:1549355063787659304>", "<:602606_mukuro:1524319005006106624>",
        "<:6002_sara:1491351595290722314>",
    ],
}

# --------------------------------------------------
# 🎪 企画組グループの自動作成
# --------------------------------------------------
target_ta_names = ["momohane", "haruka", "mukuro", "commonrue"]

selected_ta_emojis = [
    emoji for emoji in EMOJI_GROUPS.get("other", EMOJI_GROUPS.get("他", []))
    if any(name in emoji for name in target_ta_names)
]

EMOJI_GROUPS["企画組"] = (
    EMOJI_GROUPS.get("呪福", []) + 
    EMOJI_GROUPS.get("断罪", []) + 
    selected_ta_emojis
)

# スラッシュコマンドの選択肢
GROUP_CHOICES = [
    app_commands.Choice(name="Aグループ", value="A"),
    app_commands.Choice(name="呪福", value="呪福"),
    app_commands.Choice(name="断罪", value="断罪"),
    app_commands.Choice(name="他", value="他"),
    app_commands.Choice(name="企画組", value="企画組"),
    app_commands.Choice(name="卓", value="卓"),
    app_commands.Choice(name="施設っ子", value="施設っ子"),
    app_commands.Choice(name="にょた組", value="にょた組"),
    app_commands.Choice(name="ウマ娘パロ", value="ウマ娘パロ"),
    app_commands.Choice(name="仮面ライダーパロ", value="仮面ライダーパロ"),
    app_commands.Choice(name="男", value="男"),
    app_commands.Choice(name="女", value="女"),
    app_commands.Choice(name="全グループ（A除く）", value="ALL"),
    app_commands.Choice(name="全グループ", value="AALL"),
]

# --------------------------------------------------
# 3. スラッシュコマンド（/dice, /dice cp など）の定義
# --------------------------------------------------
class DiceCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # 共通の絵文字リスト取得用ヘルパー
    def get_target_emojis(self, selected_val: str) -> list:
        if selected_val == "ALL":
            all_set = set()
            for key, emojis in EMOJI_GROUPS.items():
                if key != "A":
                    all_set.update(emojis)
            return list(all_set)
        elif selected_val == "AALL":
            all_set = set()
            for emojis in EMOJI_GROUPS.values():
                all_set.update(emojis)
            return list(all_set)
        else:
            return EMOJI_GROUPS.get(selected_val, [])

    # スラッシュコマンド用の共通ダイス処理関数（1人選ぶ用）
    async def run_dice(self, interaction: discord.Interaction, group: app_commands.Choice[str]):
        selected_val = group.value

        restricted_groups = ["A", "にょた組", "AALL"]
        if selected_val in restricted_groups and interaction.user.id not in ALLOWED_USER_IDS:
            await interaction.response.send_message(
                f"⚠️ {group.name}のダイスを使用する権限がありません。",
                ephemeral=True
            )
            return

        target_emojis = self.get_target_emojis(selected_val)

        if target_emojis:
            chosen_emoji = random.choice(target_emojis)
            
            embed = discord.Embed(
                description=f"**{group.name}**\n{chosen_emoji}",
                color=0x3498DB
            )
            embed.set_author(
                name=f"{interaction.user.display_name} のダイス結果",
                icon_url=interaction.user.display_avatar.url
            )

            await interaction.response.send_message(embed=embed)
        else:
            await interaction.response.send_message(
                "絵文字リストが見つからないか、空です。", ephemeral=True
            )

    # --------------------------------------------------
    # 👥 ペア（2人）を選ぶコマンド /dice cp の定義
    # --------------------------------------------------
    @app_commands.command(name="dice_cp", description="指定したグループの中からランダムでキャラクターを2人選びます")
    @app_commands.choices(group=GROUP_CHOICES)
    async def dice_cp(self, interaction: discord.Interaction, group: app_commands.Choice[str]):
        selected_val = group.value

        # 権限チェック
        restricted_groups = ["A", "にょた組", "AALL"]
        if selected_val in restricted_groups and interaction.user.id not in ALLOWED_USER_IDS:
            await interaction.response.send_message(
                f"⚠️ {group.name}のダイスを使用する権限がありません。",
                ephemeral=True
            )
            return

        target_emojis = self.get_target_emojis(selected_val)

        # 2人選ぶため、グループに最低2人必要
        if len(target_emojis) >= 2:
            # 重複なしで2人ランダムに選出
            chosen_emojis = random.sample(target_emojis, 2)
            
            embed = discord.Embed(
                description=f"**{group.name} (CPペア)**\n{chosen_emojis[0]} 🤝 {chosen_emojis[1]}",
                color=0xE91E63
            )
            embed.set_author(
                name=f"{interaction.user.display_name} のCPダイス結果",
                icon_url=interaction.user.display_avatar.url
            )
            
            has_aria = any("_aria:" in e for e in chosen_emojis)
            has_reo = any("_reo:" in e for e in chosen_emojis)
            has_roi = any("_roi:" in e for e in chosen_emojis)

            await interaction.response.send_message(embed=embed)

            from achievement import trigger_repeatable_achievement
            if has_aria and has_reo:
                await trigger_repeatable_achievement(interaction, "dice_cp_aria_reo")
            if has_aria and has_roi:
                await trigger_repeatable_achievement(interaction, "dice_cp_aria_roi")
                
            
        elif len(target_emojis) == 1:
            await interaction.response.send_message(
                "⚠️ 選択したグループにキャラクターが1人しかいないため、ペアを組めません。", ephemeral=True
            )
        else:
            await interaction.response.send_message(
                "絵文字リストが見つからないか、空です。", ephemeral=True
            )

    # --------------------------------------------------
    # スラッシュコマンド登録（/dice, /うちの子ダイス, /うちのこダイス）
    # --------------------------------------------------
    @app_commands.command(name="dice", description="指定したグループの中からランダムで絵文字を選びます")
    @app_commands.choices(group=GROUP_CHOICES)
    async def dice(self, interaction: discord.Interaction, group: app_commands.Choice[str]):
        await self.run_dice(interaction, group)

    @app_commands.command(name="うちの子ダイス", description="指定したグループの中からランダムで絵文字を選びます")
    @app_commands.choices(group=GROUP_CHOICES)
    async def uchinoko_dice1(self, interaction: discord.Interaction, group: app_commands.Choice[str]):
        await self.run_dice(interaction, group)

    @app_commands.command(name="うちのこダイス", description="指定したグループの中からランダムで絵文字を選びます")
    @app_commands.choices(group=GROUP_CHOICES)
    async def uchinoko_dice2(self, interaction: discord.Interaction, group: app_commands.Choice[str]):
        await self.run_dice(interaction, group)

    # --------------------------------------------------
    # チャットに直打ち（「うちの子ダイス」「うちのこダイス」）で即振る処理
    # --------------------------------------------------
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return

        if message.content in ["うちの子ダイス", "うちのこダイス"]:
            target_emojis = self.get_target_emojis("ALL")

            if target_emojis:
                chosen_emoji = random.choice(target_emojis)
                
                embed = discord.Embed(
                    description=f"**全グループ（A除く）**\n{chosen_emoji}",
                    color=0x3498DB
                )
                embed.set_author(
                    name=f"{message.author.display_name} のダイス結果",
                    icon_url=message.author.display_avatar.url
                )

                await message.channel.send(embed=embed)

# Botがこのファイルを読み込むための関数（必須）
async def setup(bot: commands.Bot):
    await bot.add_cog(DiceCog(bot))

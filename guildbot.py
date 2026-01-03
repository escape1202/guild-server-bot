import discord
from discord.ext import commands
from discord import app_commands
from datetime import timedelta
import os
from dotenv import load_dotenv

# ================= ENV 강제 로드 =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH)

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("❌ DISCORD_TOKEN을 불러오지 못했습니다. .env 파일 확인하세요.")

print("✅ TOKEN 로드 성공")

# ================= 설정 =================
GUILD_ID = 1454760310471917578
WELCOME_CHANNEL_ID = 1454760311507648565
LOG_CHANNEL_ID = 1454760311314845813
AUTO_ROLE_ID = 1456966712602661092

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ================= READY =================
@bot.event
async def on_ready():
    await bot.tree.sync(guild=discord.Object(id=GUILD_ID))
    print(f"🤖 로그인 완료: {bot.user}")

# ================= EVENTS =================
@bot.event
async def on_member_join(member):
    welcome = bot.get_channel(WELCOME_CHANNEL_ID)
    role = member.guild.get_role(AUTO_ROLE_ID)

    if role:
        await member.add_roles(role)

    if welcome:
        await welcome.send(
            f"👋 {member.mention} 환영합니다!\n"
            f"현재 멤버 수: **{member.guild.member_count}명**"
        )

@bot.event
async def on_member_remove(member):
    log = bot.get_channel(LOG_CHANNEL_ID)
    if log:
        await log.send(f"🚪 {member} 서버 퇴장")

# ================= 권한 체크 =================
def is_admin(interaction: discord.Interaction):
    return interaction.user.guild_permissions.administrator

# ================= COMMANDS =================
@bot.tree.command(name="ban", description="유저 밴", guild=discord.Object(id=GUILD_ID))
async def ban(interaction: discord.Interaction, user: discord.Member, reason: str = "사유 없음"):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ 권한 없음", ephemeral=True)

    await user.ban(reason=reason)
    await interaction.response.send_message(f"🔨 {user} 밴됨")

@bot.tree.command(name="kick", description="유저 킥", guild=discord.Object(id=GUILD_ID))
async def kick(interaction: discord.Interaction, user: discord.Member, reason: str = "사유 없음"):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ 권한 없음", ephemeral=True)

    await user.kick(reason=reason)
    await interaction.response.send_message(f"👢 {user} 킥됨")

@bot.tree.command(name="timeout", description="타임아웃", guild=discord.Object(id=GUILD_ID))
async def timeout(
    interaction: discord.Interaction,
    user: discord.Member,
    minutes: int,
    reason: str = "사유 없음"
):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ 권한 없음", ephemeral=True)

    await user.timeout(timedelta(minutes=minutes), reason=reason)
    await interaction.response.send_message(f"⏱ {user} {minutes}분 타임아웃")

@bot.tree.command(name="untimeout", description="타임아웃 해제", guild=discord.Object(id=GUILD_ID))
async def untimeout(interaction: discord.Interaction, user: discord.Member):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ 권한 없음", ephemeral=True)

    await user.timeout(None)
    await interaction.response.send_message(f"✅ {user} 타임아웃 해제")

@bot.tree.command(name="purge", description="메시지 삭제", guild=discord.Object(id=GUILD_ID))
async def purge(interaction: discord.Interaction, amount: int):
    if not is_admin(interaction):
        return await interaction.response.send_message("❌ 권한 없음", ephemeral=True)

    await interaction.channel.purge(limit=amount)
    await interaction.response.send_message(f"🧹 {amount}개 삭제됨", ephemeral=True)

@bot.tree.command(name="userinfo", description="유저 정보", guild=discord.Object(id=GUILD_ID))
async def userinfo(interaction: discord.Interaction, user: discord.Member = None):
    user = user or interaction.user
    embed = discord.Embed(title="유저 정보", color=discord.Color.blue())
    embed.add_field(name="이름", value=str(user), inline=False)
    embed.add_field(name="ID", value=user.id, inline=False)
    embed.add_field(name="가입일", value=user.joined_at.strftime("%Y-%m-%d"), inline=False)
    embed.set_thumbnail(url=user.avatar.url if user.avatar else None)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="serverinfo", description="서버 정보", guild=discord.Object(id=GUILD_ID))
async def serverinfo(interaction: discord.Interaction):
    g = interaction.guild
    embed = discord.Embed(title="서버 정보", color=discord.Color.green())
    embed.add_field(name="이름", value=g.name)
    embed.add_field(name="멤버 수", value=g.member_count)
    embed.add_field(name="생성일", value=g.created_at.strftime("%Y-%m-%d"))
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="ping", description="핑 체크", guild=discord.Object(id=GUILD_ID))
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(f"🏓 {round(bot.latency * 1000)}ms")

# ================= RUN =================
bot.run(TOKEN)

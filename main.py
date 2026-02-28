
import discord
from discord.ext import commands
import json
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

if not os.path.exists("veri.json"):
    with open("veri.json", "w") as f:
        json.dump({}, f)


def veri_yukle():
    try:
        with open("veri.json", "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
    
        with open("veri.json", "w") as f:
            json.dump({}, f)
        return {}


def veri_kaydet(data):
    with open("veri.json", "w") as f:
        json.dump(data, f, indent=4)


def oyuncu_kontrol(user_id):
    data = veri_yukle()
    if str(user_id) not in data:
        data[str(user_id)] = {"para": 100, "ekin": 0, "sonekim": "2025-08-12T20:00:00"}
        veri_kaydet(data)


@bot.event
async def on_ready():
    print(f"{bot.user} olarak giriş yapıldı!")


@bot.command()
async def bilgi(ctx):
    oyuncu_kontrol(ctx.author.id)
    data = veri_yukle()
    user_data = data[str(ctx.author.id)]
    await ctx.send(f"💰 Para: {user_data['para']} | 🌱 Ekin: {user_data['ekin']}")


@bot.command()
async def ek(ctx):
    oyuncu_kontrol(ctx.author.id)
    data = veri_yukle()
    user_data = data[str(ctx.author.id)]
    if user_data["ekin"] > 0:
        await ctx.send("🌱 Daha önceden ekili bir ekinin var!")
    else:
        user_data["ekin"] += 1
        simdi = datetime.utcnow()
        user_data["sonekim"] = datetime.isoformat(simdi)
        veri_kaydet(data)
        await ctx.send("🌱 Bir ekin ektin!")
        


@bot.command()
async def hasat(ctx):
    oyuncu_kontrol(ctx.author.id)
    data = veri_yukle()
    user_data = data[str(ctx.author.id)]

    if user_data["ekin"] == 0:
        await ctx.send("😕 Hasat edecek ekinin yok.")
        return
    

    sonekimstr = user_data.get("sonekim")
    
    sonekim = datetime.fromisoformat(sonekimstr)
    simdi = datetime.utcnow()
    if ((simdi - sonekim) < timedelta(hours=1)):
        kalan = timedelta(hours=1) - (simdi - sonekim)
        dakika = int(kalan.total_seconds() // 60)
        await ctx.send(f"⏳ Ekinler henüz olgunlaşmadı! {dakika} dakika daha beklemelisin.")
        return

    

    kazanc = user_data["ekin"] * 10
    user_data["para"] += kazanc
    await ctx.send(f"🌾 {user_data['ekin']} ekin hasat ettin ve {kazanc} 💰 kazandın!")
    user_data["ekin"] = 0
    veri_kaydet(data)


load_dotenv()
bot.run(os.getenv("DISCORD_TOKEN"))
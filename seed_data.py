"""
Seed the SQLite database with realistic sample reviews for demo purposes.
Products: Noise Buds Connect 2 vs Noise Shots X5 Pro
"""
import sqlite3
import os
import random
from datetime import datetime, timedelta

DB_PATH = os.environ.get("DB_PATH", "data/vera.db")

PRODUCT_A_ID = os.environ.get("PRODUCT_A_ID", "noise_buds_connect2")
PRODUCT_A_NAME = os.environ.get("PRODUCT_A_NAME", "Noise Buds Connect 2")
PRODUCT_B_ID = os.environ.get("PRODUCT_B_ID", "noise_shots_x5pro")
PRODUCT_B_NAME = os.environ.get("PRODUCT_B_NAME", "Noise Shots X5 Pro")

REVIEWS_A = [
    # Sound Quality
    (5, "Punchy bass, crisp mids", "The sound quality on these earbuds is honestly impressive for the price. Bass is tight and punchy, vocals are clear. Not audiophile-grade but better than anything I've used under ₹2000.", "positive", "Sound Quality,Value for Money"),
    (4, "Good but slightly bass-heavy", "Sound is good overall. Bass lovers will enjoy it but I wish the mids were a bit more balanced. For Bollywood and EDM it's perfect though.", "positive", "Sound Quality"),
    (3, "Average sound for the price", "Sound is okay. Nothing special. The mids feel a bit muddy compared to my old JBL earphones. Clarity could be better.", "neutral", "Sound Quality"),
    (5, "Crisp audio, great soundstage", "Surprisingly wide soundstage for TWS earbuds at this price point. Really enjoyed listening to acoustic tracks on these.", "positive", "Sound Quality"),
    (2, "Tinny highs at high volume", "At higher volumes the highs become quite tinny and fatiguing. Better at low-medium volumes.", "negative", "Sound Quality"),
    # ANC
    (4, "ANC works in office settings", "The ANC is effective enough for office noise and AC hum. Doesn't work great on buses or metros but for desk work it's fine.", "positive", "ANC"),
    (3, "ANC is mediocre at best", "Compared to Sony or Bose, the ANC is a joke. But compared to other earbuds in this range, it's acceptable. Kills maybe 40% of ambient noise.", "neutral", "ANC"),
    (4, "Surprisingly good ANC for budget TWS", "Did not expect ANC to actually work on ₹2k earbuds. It's not perfect but it genuinely helps in noisy environments.", "positive", "ANC"),
    (2, "ANC introduces hissing", "When ANC is on there's a noticeable hiss/white noise that is more annoying than the ambient sound it blocks. Very disappointing.", "negative", "ANC"),
    (5, "ANC is best in class for this price", "I've tried 5 budget TWS earbuds and the ANC on Connect 2 beats all of them. Great for WFH.", "positive", "ANC"),
    # Battery Life
    (5, "8 hours on a charge is real", "Noise claims 8 hours per charge and I'm getting around 7.5 with ANC off. That's honestly impressive. The case adds another 24 hours.", "positive", "Battery Life"),
    (4, "Good battery, charges fast too", "Battery lasts a full workday easily. USB-C charging is a blessing. Topped up in under an hour.", "positive", "Battery Life"),
    (3, "Battery life drops with ANC on", "With ANC off I get 7+ hours. With ANC on it drops to around 4.5 hours. Not ideal for long commutes.", "neutral", "Battery Life,ANC"),
    (5, "32 hours total with case is excellent", "The combined 32 hours is real. I charge once a week and that's plenty for daily use.", "positive", "Battery Life"),
    (2, "Case battery indicator is unreliable", "The LED indicator on the case doesn't accurately show battery level. Thought it was full but buds died mid-call.", "negative", "Battery Life"),
    # Comfort
    (5, "Perfect fit, wore for 4 hours straight", "The ear tips are soft and the fit is secure without being painful. Wore them for 4 hours on a flight without any ear fatigue.", "positive", "Comfort"),
    (4, "Lightweight and comfortable", "Very lightweight earbuds. The multiple ear tip sizes are helpful. Found my fit on the medium ones.", "positive", "Comfort"),
    (2, "Keeps falling out during workouts", "The fit is not secure enough for gym use. Falls out when I'm running or doing jumping jacks. Not workout-friendly despite claims.", "negative", "Comfort"),
    (3, "Comfortable initially, gets uncomfortable after 2 hours", "First two hours are fine but after that my ears start to hurt. Might be the size of my ear canals though.", "neutral", "Comfort"),
    (5, "Ergonomic design actually works", "The stem design is ergonomic and the buds sit flush without sticking out awkwardly. Looks and feels premium.", "positive", "Comfort"),
    # Build Quality
    (4, "Solid plastic, feels durable", "The plastic doesn't feel cheap. The case hinge is tight and the earbuds feel solid. Happy with build quality for the price.", "positive", "Build Quality"),
    (2, "Right earbud stopped working after 2 weeks", "Right earbud just stopped producing sound after 2 weeks. Noise customer support is taking forever to respond.", "negative", "Build Quality"),
    (3, "Case scratches easily", "The case picks up scratches very easily. Wish it had a matte or rubberized finish instead of the glossy plastic.", "neutral", "Build Quality"),
    (5, "IPX5 rating is accurate, survived rain", "Got caught in rain with these on and they survived completely fine. IPX5 rating appears to be genuine.", "positive", "Build Quality"),
    (4, "Better build than expected at this price", "Honestly surprised by the build quality. The magnets in the case are strong, earbuds snap in satisfyingly.", "positive", "Build Quality"),
    # Microphone
    (4, "Mic quality is clear for calls", "People on the other end say they can hear me clearly even in moderately noisy environments. Happy with the mic.", "positive", "Microphone"),
    (2, "Mic picks up too much background noise", "In any mildly noisy environment the mic picks up everything. WFH calls are fine but outdoor calls are unusable.", "negative", "Microphone"),
    (3, "Average mic, passable for casual calls", "Mic is okay for quick calls. I wouldn't use it for important meetings or recordings.", "neutral", "Microphone"),
    (5, "Mic is surprisingly good for meetings", "Used these for a 2-hour Zoom call and had zero complaints from colleagues about audio quality. Really impressed.", "positive", "Microphone"),
    # Connectivity
    (5, "Instant pairing, rock-solid connection", "Pairs instantly with my phone every time I open the case. Zero dropouts in 3 months of daily use.", "positive", "Connectivity"),
    (3, "Occasional Bluetooth dropouts", "Connection drops occasionally when walking past WiFi routers. Not a dealbreaker but worth noting.", "neutral", "Connectivity"),
    (4, "Multipoint connection actually works", "Can stay connected to my phone and laptop simultaneously. Switching between them is seamless.", "positive", "Connectivity"),
    (2, "Lag on videos is noticeable", "There is a noticeable lag when watching YouTube videos in normal mode. The low-latency gaming mode helps but who wants to always be in gaming mode?", "negative", "Connectivity"),
    # Value for Money
    (5, "Best ₹1999 I've spent on audio", "At ₹1999 during the sale these are absolutely unbeatable. ANC, 32hr battery, solid sound — nothing else comes close.", "positive", "Value for Money"),
    (4, "Great value, minor compromises", "You're making some compromises — mic isn't great, ANC isn't Sony-level — but for the price, you're getting a lot.", "positive", "Value for Money"),
    (5, "Stole the show at this price point", "Competitors are charging 2-3x for similar features. Noise is doing an incredible job at democratizing good audio.", "positive", "Value for Money"),
    (3, "Good value but Boat offers competition", "boAt Airdopes 141 at a similar price gives a run for money. Noise wins on ANC, boAt on bass.", "neutral", "Value for Money"),
]

REVIEWS_B = [
    # Sound Quality
    (5, "Studio-grade sound at mid-range price", "The X5 Pro sound is noticeably better than the Connect 2. More detail in highs, deeper and more controlled bass. Feels like a proper upgrade.", "positive", "Sound Quality"),
    (5, "Best sound in its price segment", "Tried Wings, boAt, pTron at similar prices — X5 Pro absolutely destroys them all on sound quality. The soundstage is exceptional.", "positive", "Sound Quality"),
    (4, "Excellent EQ through the app", "The companion app EQ makes a huge difference. With a custom profile this becomes an audiophile-friendly earbud. Impressive.", "positive", "Sound Quality,App"),
    (3, "Good sound but overly tuned for bass", "Factory default tuning is too bass-heavy for my taste. The mids and highs suffer. App helps but you shouldn't need to tune it.", "neutral", "Sound Quality"),
    (2, "Distortion at high volumes", "At 80%+ volume I notice distortion especially in the mids. Disappointing for a premium product in this range.", "negative", "Sound Quality"),
    # ANC
    (5, "ANC is industry-leading at this price", "The hybrid ANC on X5 Pro is genuinely impressive. It rivals earbuds costing ₹6000+. Road noise, office chatter — all significantly reduced.", "positive", "ANC"),
    (5, "40dB noise cancellation is no joke", "The 40dB noise cancellation claim is actually close to reality. I can work in a cafe without being disturbed. Highly recommend.", "positive", "ANC"),
    (4, "ANC + transparency mode both excellent", "Not only is the ANC great, the transparency mode sounds natural. Switching between modes mid-call is seamless.", "positive", "ANC"),
    (3, "ANC good but ear pressure discomfort", "ANC works well but after 30-40 minutes of use I feel pressure in my ears. Had to switch to transparency mode frequently.", "neutral", "ANC"),
    (4, "Better ANC than Connect 2", "I had the Connect 2 before. X5 Pro ANC is significantly better. Worth the price jump just for this.", "positive", "ANC"),
    # Battery Life
    (4, "10 hours is accurate, impressive", "Getting a genuine 9.5-10 hours per charge with ANC on medium. That's excellent. The case adds another 30 hours.", "positive", "Battery Life"),
    (5, "40 hours total is real", "Verified the 40-hour total battery life through actual usage. Absolutely best in class for the price.", "positive", "Battery Life"),
    (3, "Battery drain is fast with ANC on max", "Max ANC kills the battery fast — about 5-6 hours. Medium ANC gives the advertised 10 hours.", "neutral", "Battery Life,ANC"),
    (2, "Fast charging promised but slow in reality", "The fast charging claim is misleading. Takes about 45 minutes to charge from 0 to 100, not the 20 minutes they claim.", "negative", "Battery Life"),
    (5, "Week-long use without case top-up", "Used these for 5 days straight, multiple hours daily, without needing to charge the case. That's insane battery life.", "positive", "Battery Life"),
    # Comfort
    (3, "Heavier than Connect 2, noticeable on long use", "The X5 Pro is heavier due to the extra hardware for hybrid ANC. After 3+ hours the weight is noticeable in ears.", "neutral", "Comfort"),
    (4, "Ear tip quality is premium", "The silicone ear tips are noticeably higher quality than budget TWS. Comfortable for extended use.", "positive", "Comfort"),
    (2, "Stem design causes ear canal pressure", "The angled stem pushes the earbud deeper than I'd like. Causes discomfort during extended sessions.", "negative", "Comfort"),
    (5, "Perfect fit for sports and commute", "Whether running or sitting at a desk, the fit remains secure and comfortable. The ear fins are a great addition.", "positive", "Comfort"),
    (3, "Medium ear tips too small, large too big", "Frustrating that there's no size between medium and large. Wish they included an XL or a wider variety of sizes.", "neutral", "Comfort"),
    # Build Quality
    (5, "Premium build, feels expensive", "The metal accents, matte finish case, and solid earbud body all scream premium. Doesn't feel like a budget product at all.", "positive", "Build Quality"),
    (5, "Case hinge is smooth and sturdy", "The case opens and closes with satisfying resistance. No wobble. The magnetic closure is strong.", "positive", "Build Quality"),
    (4, "IPX6 rating gives confidence for workouts", "Used these during intense gym sessions and rainy morning runs. Zero issues. IPX6 means business.", "positive", "Build Quality"),
    (2, "Earbud stem started cracking after 1 month", "The left earbud stem has a visible crack near the base after just 1 month of regular use. Quality control issue.", "negative", "Build Quality"),
    (3, "Glossy finish attracts fingerprints badly", "The glossy inner case is a fingerprint magnet. Looks dirty within a day. Should have gone with matte throughout.", "neutral", "Build Quality"),
    # Microphone
    (5, "Best microphone on any TWS I've tried under ₹5k", "WFH for 6 months now exclusively using X5 Pro for calls. Everyone says I sound clear. The 6-mic array makes a real difference.", "positive", "Microphone"),
    (4, "ENC works great for outdoor calls", "Even on the street with traffic, people can hear me clearly. The environmental noise cancellation on calls is legitimately good.", "positive", "Microphone"),
    (3, "Mic quality inconsistent — good sometimes, bad sometimes", "Had calls where I sounded great and calls where people said I was cutting out. Inconsistent performance.", "neutral", "Microphone"),
    (4, "Way better mic than entry-level buds", "Coming from Connect 2, the mic upgrade is substantial. More clarity, less background noise pickup.", "positive", "Microphone"),
    # Connectivity
    (5, "Bluetooth 5.3 is a game changer", "Zero dropouts even in dense WiFi environments. The Bluetooth 5.3 stability is noticeably better than older versions.", "positive", "Connectivity"),
    (4, "Multipoint works flawlessly", "Connected to phone, tablet, and laptop simultaneously. Switching between them is instant and automatic.", "positive", "Connectivity"),
    (3, "Initial pairing finicky", "Took me 4-5 attempts to pair initially. Once paired the first time, subsequent connections are automatic though.", "neutral", "Connectivity"),
    (5, "Low latency mode is genuinely low latency", "Gaming mode gets it to around 45ms which is genuinely imperceptible. Great for mobile gaming.", "positive", "Connectivity"),
    # Value for Money
    (4, "Premium feel, mid-range price", "At ₹3499 you're getting features that cost ₹7000+ from Sony or JBL. The value proposition is hard to argue with.", "positive", "Value for Money"),
    (5, "Best upgrade from Connect 2", "Spent ₹1500 more than Connect 2 and got significantly better ANC, sound, mic, and battery. Worth every rupee.", "positive", "Value for Money"),
    (3, "Good but Connect 2 is better value", "X5 Pro is a good product but for casual listeners the Connect 2 is 80% of the experience at 60% of the cost.", "neutral", "Value for Money"),
    (4, "Price to performance ratio is excellent", "Noise consistently delivers best-in-class P:P ratio. X5 Pro continues that tradition.", "positive", "Value for Money"),
    # App
    (4, "App has useful features, minor bugs", "The companion app has EQ, ANC levels, low-latency toggle, and find my buds. Some bugs but overall useful.", "positive", "App"),
    (3, "App is basic compared to Sony's", "The app works but lacks the refinement of Sony Headphones Connect. EQ presets are limited.", "neutral", "App"),
    (5, "App customization is a standout feature", "Being able to customize touch controls, EQ, and ANC intensity from the app is genuinely useful. Not just gimmicky.", "positive", "App"),
    (2, "App crashes on Android 14", "The app crashes consistently on my Pixel 8. Had to use a workaround. Needs an urgent update.", "negative", "App"),
]

def seed_database():
    from agent.tools.database import init_db, get_connection, db_is_empty
    init_db()
    if not db_is_empty():
        print("Database already has data. Skipping seed.")
        return

    print("Seeding database with sample review data...")
    conn = get_connection()
    c = conn.cursor()

    base_date = datetime.now() - timedelta(days=60)

    for i, (rating, title, body, sentiment, themes) in enumerate(REVIEWS_A):
        review_date = (base_date + timedelta(days=random.randint(0, 55))).strftime("%Y-%m-%d")
        c.execute(
            "INSERT INTO reviews (product_id, product_name, rating, title, body, sentiment, themes, review_date) VALUES (?,?,?,?,?,?,?,?)",
            (PRODUCT_A_ID, PRODUCT_A_NAME, rating, title, body, sentiment, themes, review_date)
        )

    for i, (rating, title, body, sentiment, themes) in enumerate(REVIEWS_B):
        review_date = (base_date + timedelta(days=random.randint(0, 55))).strftime("%Y-%m-%d")
        c.execute(
            "INSERT INTO reviews (product_id, product_name, rating, title, body, sentiment, themes, review_date) VALUES (?,?,?,?,?,?,?,?)",
            (PRODUCT_B_ID, PRODUCT_B_NAME, rating, title, body, sentiment, themes, review_date)
        )

    conn.commit()
    conn.close()
    print(f"Seeded {len(REVIEWS_A)} reviews for {PRODUCT_A_NAME} and {len(REVIEWS_B)} reviews for {PRODUCT_B_NAME}.")

if __name__ == "__main__":
    seed_database()

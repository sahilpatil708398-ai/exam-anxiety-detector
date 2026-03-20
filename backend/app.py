from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import random

app = Flask(__name__)
CORS(app)

WEIGHTS = {
    "sleep_hours": 0.15,
    "heart_rate": 0.20,
    "study_hours": 0.10,
    "caffeine_cups": 0.10,
    "appetite_loss": 0.12,
    "concentration": 0.13,
    "physical_symptoms": 0.10,
    "negative_thoughts": 0.10,
}

def normalize_sleep(hours):
    if hours >= 8: return 0.0
    elif hours >= 6: return 0.3
    elif hours >= 4: return 0.6
    else: return 1.0

def normalize_heart_rate(bpm):
    if bpm <= 70: return 0.0
    elif bpm <= 80: return 0.2
    elif bpm <= 90: return 0.5
    elif bpm <= 100: return 0.75
    else: return 1.0

def normalize_study_hours(hours):
    if 4 <= hours <= 7: return 0.1
    elif hours > 10: return 0.9
    elif hours > 8: return 0.6
    elif hours < 2: return 0.7
    else: return 0.3

def normalize_caffeine(cups):
    if cups == 0: return 0.0
    elif cups == 1: return 0.2
    elif cups == 2: return 0.4
    elif cups == 3: return 0.65
    else: return 1.0

def compute_anxiety_score(data):
    scores = {
        "sleep_hours": normalize_sleep(data.get("sleep_hours", 7)),
        "heart_rate": normalize_heart_rate(data.get("heart_rate", 70)),
        "study_hours": normalize_study_hours(data.get("study_hours", 5)),
        "caffeine_cups": normalize_caffeine(data.get("caffeine_cups", 1)),
        "appetite_loss": data.get("appetite_loss", 0) / 10.0,
        "concentration": data.get("concentration", 5) / 10.0,
        "physical_symptoms": data.get("physical_symptoms", 0) / 10.0,
        "negative_thoughts": data.get("negative_thoughts", 0) / 10.0,
    }
    weighted_sum = sum(scores[k] * WEIGHTS[k] for k in scores)
    total_weight = sum(WEIGHTS.values())
    return round((weighted_sum / total_weight) * 100, 1), scores

def get_level(score):
    if score < 25: return "Low", "#22c55e"
    elif score < 50: return "Moderate", "#f59e0b"
    elif score < 75: return "High", "#f97316"
    else: return "Severe", "#ef4444"

def get_recommendations(score, data):
    recs = []
    if data.get("sleep_hours", 7) < 6:
        recs.append({"icon": "🌙", "title": "Improve Sleep", "text": "Aim for 7-9 hours of sleep. Try a consistent bedtime routine and avoid screens 1 hour before bed."})
    if data.get("caffeine_cups", 1) >= 3:
        recs.append({"icon": "☕", "title": "Reduce Caffeine", "text": "Cut down to 1-2 cups per day. Swap afternoon coffee for herbal tea or water."})
    if data.get("study_hours", 5) > 9:
        recs.append({"icon": "📚", "title": "Take Study Breaks", "text": "Use the Pomodoro Technique: 25 min study + 5 min break. Avoid studying more than 8 hours/day."})
    if data.get("negative_thoughts", 0) >= 6:
        recs.append({"icon": "🧠", "title": "Mindfulness Practice", "text": "Try 10 minutes of deep breathing or guided meditation. Challenge negative thoughts with evidence."})
    if data.get("physical_symptoms", 0) >= 6:
        recs.append({"icon": "🏃", "title": "Physical Activity", "text": "30 minutes of light exercise (walking, yoga) can significantly reduce physical anxiety symptoms."})
    if data.get("heart_rate", 70) > 90:
        recs.append({"icon": "💓", "title": "Relaxation Techniques", "text": "Practice box breathing: inhale 4s, hold 4s, exhale 4s, hold 4s. Repeat 5 times when anxious."})
    if data.get("appetite_loss", 0) >= 6:
        recs.append({"icon": "🥗", "title": "Maintain Nutrition", "text": "Even small, regular meals help stabilize mood. Focus on protein, complex carbs, and omega-3s."})
    if score >= 70:
        recs.append({"icon": "👨‍⚕️", "title": "Seek Professional Help", "text": "Your anxiety level is high. Consider speaking with a counselor, therapist, or trusted teacher."})
    if not recs:
        recs.append({"icon": "🌟", "title": "Keep It Up!", "text": "You're managing exam stress well. Continue your healthy habits and trust your preparation."})
    return recs

def get_summary_message(level):
    msgs = {
        "Low": "Great news! Your anxiety levels are well-managed. You're in good shape for your exam.",
        "Moderate": "You're experiencing some exam stress — this is normal! Small adjustments can help.",
        "High": "Your anxiety is elevated. Focus on self-care and use the strategies below.",
        "Severe": "Your anxiety is significantly high. Please reach out to someone for support today."
    }
    return msgs.get(level, "")

# ─── SMART CHAT ENGINE (no API key needed) ───────────

RESPONSES = {
    "sleep": [
        "😴 Struggling to sleep before exams is very common! Try the 4-7-8 method: inhale for 4 seconds, hold for 7, exhale for 8. Also avoid your phone at least 30 minutes before bed.",
        "🌙 Poor sleep worsens anxiety. Keep your room cool and dark, and try writing down your worries before bed to offload them from your mind.",
        "💤 Even 6 solid hours beats 8 restless ones. Avoid caffeine after 2pm and try a short walk in the evening to help your body wind down."
    ],
    "nervous": [
        "😌 Feeling nervous is your body preparing to perform — it's not your enemy! Try box breathing: inhale 4s, hold 4s, exhale 4s, hold 4s. It activates your calm nervous system.",
        "🧘 When nerves hit, ground yourself with 5-4-3-2-1: name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste. It brings you to the present.",
        "💪 Nervousness means you care — and that's good! Do 10 jumping jacks or a quick walk. Physical movement burns off stress hormones fast."
    ],
    "calm": [
        "🌊 To calm down fast: splash cold water on your face, take 3 slow deep breaths, and remind yourself — you have prepared. One breath at a time.",
        "🧘 Progressive muscle relaxation: tense each muscle group for 5 seconds then release, starting from toes up to your face. Takes about 5 minutes and works wonders.",
        "🎵 Calming music like lo-fi or nature sounds can lower cortisol within minutes. Try it during a light review instead of intense studying."
    ],
    "study": [
        "📚 The Pomodoro method: study for 25 minutes, then take a 5-minute break. After 4 rounds, take a 20-minute break. Your brain retains much more this way.",
        "🧠 Active recall beats re-reading: close your notes and write down everything you remember, then check. This improves memory retention by up to 50%.",
        "⏰ Don't study more than 8-9 hours a day — it leads to diminishing returns and spikes anxiety. Quality over quantity always wins before an exam."
    ],
    "breathing": [
        "🫁 Box breathing: breathe IN for 4 counts, HOLD for 4, breathe OUT for 4, HOLD for 4. Repeat 4 times. Navy SEALs use this in high-pressure situations!",
        "💨 Try 4-7-8: inhale through your nose for 4 seconds, hold for 7, then exhale slowly through your mouth for 8 seconds. It acts like a natural tranquilizer.",
        "🌬️ Even one slow deep breath helps. Inhale until your belly expands (not just chest), hold briefly, then exhale fully. Do this 5 times to feel the difference."
    ],
    "eat": [
        "🥗 Even with low appetite, try eating small portions regularly. Bananas, oats, and nuts are great exam foods — they stabilize blood sugar and boost focus.",
        "🍳 Skipping meals worsens anxiety by dropping your blood sugar. Even a small snack of protein + carbs like peanut butter on toast gives your brain the fuel it needs.",
        "🧃 Stay hydrated! Even mild dehydration worsens concentration and mood. Aim for 6-8 glasses of water a day and reduce caffeine which dehydrates you."
    ],
    "focus": [
        "🎯 Can't focus? It might be mental fatigue, not laziness. Take a 10-minute break away from screens, then return. Even a short reset dramatically improves concentration.",
        "🎧 Try studying with lo-fi music or white noise to block distractions. Silence works too if you prefer it — whatever reduces mental friction for you.",
        "📵 Put your phone in another room while studying. Even having it face-down nearby reduces focus by up to 20%. Out of sight, out of mind!"
    ],
    "negative": [
        "💭 When thoughts spiral, ask: 'Is this a fact or a feeling?' Usually it's a feeling. Then ask: 'What would I tell a friend in this situation?' Be that friend to yourself.",
        "🌟 Try reframing: instead of 'I'm going to fail', say 'I've prepared as best I can and I'll do my best today.' Your brain believes what you repeat to it.",
        "📝 Write down your 3 biggest worries and then write one realistic counter-argument for each. This externalizes anxiety and helps your rational brain take over."
    ],
    "heart": [
        "💓 A racing heart before exams is normal — it's adrenaline! To slow it, try the physiological sigh: double inhale through your nose, then one long exhale through your mouth.",
        "❤️ Hold your breath for 10 seconds or splash cold water on your face — both activate the vagus nerve which naturally calms your heart rate.",
        "🧘 Your heart rate will drop once the exam begins and your focus kicks in. Until then, breathe slowly — your heart follows your breath."
    ],
    "stress": [
        "😤 Exam stress in small amounts actually improves performance! The key is keeping it manageable. Regular breaks, sleep, and breathing exercises are your best tools.",
        "🌿 Physical movement is one of the fastest stress relievers. Even a 10-minute walk outside reduces cortisol and clears your head significantly.",
        "🤝 Talk to someone you trust about how you're feeling. Verbalizing stress reduces its intensity — it's not weakness, it's smart emotional management."
    ],
    "help": [
        "💬 You can ask me about: sleep tips, breathing exercises, calming nerves, study strategies, dealing with negative thoughts, or what to eat before exams. What's on your mind?",
        "🧠 I'm Jora and I'm here to help with science-backed tips for managing exam anxiety. What's bothering you the most right now — sleep, nerves, focus, or something else?",
        "👋 Try asking things like: 'How do I sleep better?', 'Give me a breathing exercise', 'I can't focus', or 'I'm feeling nervous about tomorrow'."
    ],
    "default": [
        "🧠 Exam anxiety is manageable with the right techniques. The most important things are: consistent sleep, regular short breaks, and breathing exercises when stress peaks.",
        "💡 Start with the basics: drink water, take a 5-minute walk, and do 5 slow deep breaths. These simple steps can reset your stress response quickly.",
        "🌟 You're doing well by seeking help — that's a sign of strength! Focus on what you can control: your breathing, your next 25 minutes of study, and your self-talk."
    ]
}

KEYWORD_MAP = {
    "sleep":    ["sleep", "insomnia", "rest", "tired", "cant sleep", "can't sleep", "awake", "night", "bed", "wake"],
    "nervous":  ["nervous", "nerves", "anxious", "anxiety", "scared", "fear", "panic", "worried", "worry", "shaking"],
    "calm":     ["calm", "relax", "chill", "settle", "peace", "peaceful", "soothe"],
    "study":    ["study", "studying", "revision", "revise", "learn", "memorize", "remember", "pomodoro"],
    "breathing":["breath", "breathing", "breathe", "inhale", "exhale", "hyperventilate"],
    "eat":      ["eat", "food", "appetite", "hungry", "meal", "nutrition", "diet", "stomach", "nausea"],
    "focus":    ["focus", "distract", "concentration", "attention", "mind wanders", "cant focus", "can't focus"],
    "negative": ["negative", "thought", "thinking", "fail", "failure", "stupid", "hopeless", "useless", "worthless"],
    "heart":    ["heart", "heartbeat", "palpitation", "chest", "racing", "pulse", "bpm"],
    "stress":   ["stress", "stressed", "pressure", "overwhelm", "overwhelmed", "too much", "burnout"],
    "help":     ["help", "what can you", "tips", "advice", "suggest", "hi", "hello", "hey", "start"]
}

CRISIS_WORDS = ["suicide", "kill myself", "end my life", "don't want to live", "self harm", "hurt myself"]

def get_chat_response(message, context=None):
    msg_lower = message.lower()
    if any(w in msg_lower for w in CRISIS_WORDS):
        return "💙 I'm really glad you reached out. What you're feeling sounds serious and you deserve real support. Please talk to a school counselor, a trusted adult, or call a mental health helpline right away. You matter."

    matched = "default"
    best = 0
    for cat, kws in KEYWORD_MAP.items():
        count = sum(1 for kw in kws if kw in msg_lower)
        if count > best:
            best = count
            matched = cat

    reply = random.choice(RESPONSES[matched])

    if context and context.get("score") and context["score"] >= 70 and matched in ["nervous", "stress", "negative"]:
        reply += f" Since your anxiety score is {context['score']} ({context.get('level','')}), I especially recommend using the 🫁 breathing button on this page before your next session."

    return reply

# ─── ROUTES ──────────────────────────────────────────

@app.route("/api/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        required = ["sleep_hours","heart_rate","study_hours","caffeine_cups","appetite_loss","concentration","physical_symptoms","negative_thoughts"]
        for field in required:
            if field not in data:
                return jsonify({"error": f"Missing field: {field}"}), 400
        score, breakdown = compute_anxiety_score(data)
        level, color = get_level(score)
        return jsonify({
            "score": score, "level": level, "color": color,
            "breakdown": {k: round(v * 100, 1) for k, v in breakdown.items()},
            "recommendations": get_recommendations(score, data),
            "timestamp": datetime.now().isoformat(),
            "message": get_summary_message(level)
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        if not data or "message" not in data:
            return jsonify({"error": "No message provided"}), 400
        message = data["message"].strip()
        if not message:
            return jsonify({"error": "Empty message"}), 400
        context = data.get("context", {})
        reply = get_chat_response(message, context)
        return jsonify({"reply": reply, "timestamp": datetime.now().isoformat()}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "message": "Exam Anxiety Detector API is running"}), 200

if __name__ == "__main__":
    print("Exam Anxiety Detector API starting at http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)

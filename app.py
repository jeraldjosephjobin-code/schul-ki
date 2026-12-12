import os
from datetime import datetime
import streamlit as st
from google import genai
from google.genai import types

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Schul-KI Deutschland | NotebookLM für die Schule",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CUSTOM CSS ---
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.2rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
    }
    .main-header p {
        margin: 0.4rem 0 0 0;
        opacity: 0.9;
        font-size: 1rem;
    }
    .badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-bottom: 1rem;
    }
    .badge {
        background-color: #eff6ff;
        color: #1e40af;
        border: 1px solid #bfdbfe;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- OPERATOR DEFINITIONS ---
OPERATOR_INFO = {
    "nennen / aufzählen (AFB I)": "Fakten, Begriffe oder Beispiele ohne lange Erklärung knapp und präzise auflisten.",
    "beschreiben (AFB I)": "Wesentliche Merkmale, Abläufe oder Sachverhalte sachlich, strukturiert und in eigenen Worten darstellen.",
    "zusammenfassen (AFB I)": "Kernaussagen eines Textes oder Sachverhalts kurz, sachlich und auf das Wesentliche beschränkt wiedergeben.",
    "erklären (AFB II)": "Einen Sachverhalt durch Ursachen, Zusammenhänge und Beispiele verständlich machen.",
    "analysieren / untersuchen (AFB II)": "Materialien oder Texte gezielt nach bestimmten Kriterien (z. B. Aufbau, Sprache, Argumente) untersuchen und deuten.",
    "vergleichen (AFB II)": "Gemeinsamkeiten und Unterschiede nach klaren Kriterien gegenüberstellen.",
    "einordnen (AFB II)": "Einen Sachverhalt in einen größeren historischen, gesellschaftlichen oder fachlichen Zusammenhang stellen.",
    "beurteilen (AFB III)": "Zu einem Sachverhalt auf Basis von Fachwissen und Kriterien ein begründetes eigenes Urteil fällen.",
    "bewerten / Stellung nehmen (AFB III)": "Wie beurteilen, jedoch zusätzlich mit eigener Wertung und persönlicher Positionierung.",
    "erörtern / diskutieren (AFB III)": "Pro- und Contra-Argumente abwägen und zu einem begründeten Fazit kommen.",
}

# --- SESSION STATE ---
if "sources" not in st.session_state:
    st.session_state["sources"] = []  # list of {"name": str, "type": "text"|"pdf", "content": str|bytes}
if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = []
if "history" not in st.session_state:
    st.session_state["history"] = []
if "generated_q" not in st.session_state:
    st.session_state["generated_q"] = ""
if "hint_text" not in st.session_state:
    st.session_state["hint_text"] = ""
if "sample_solution" not in st.session_state:
    st.session_state["sample_solution"] = ""
if "studio_output" not in st.session_state:
    st.session_state["studio_output"] = ""


# --- HELPERS ---
def get_client(api_key: str):
    if not api_key or not api_key.strip():
        return None
    return genai.Client(api_key=api_key.strip())


def build_contents_with_sources(prompt: str):
    """Builds multimodal Gemini contents including all uploaded text & PDF sources."""
    parts = []
    if st.session_state["sources"]:
        parts.append("Nutze die folgenden hochgeladenen Lernquellen des Schülers:\n")
        for idx, src in enumerate(st.session_state["sources"], start=1):
            if src["type"] == "text":
                parts.append(f"\n--- QUELLE {idx}: {src['name']} ---\n{src['content']}\n")
            elif src["type"] == "pdf":
                parts.append(f"\n--- QUELLE {idx} (PDF): {src['name']} ---\n")
                parts.append(types.Part.from_bytes(data=src["content"], mime_type="application/pdf"))
    parts.append(f"\n--- AUFGABE / ANFRAGE ---\n{prompt}")
    return parts


def generate_with_sources(client, prompt: str) -> str:
    contents = build_contents_with_sources(prompt)
    res = client.models.generate_content(model="gemini-2.5-flash", contents=contents)
    return (res.text or "").strip()


# --- SIDEBAR ---
st.sidebar.header("⚙️ Einstellungen")

# Load API key from Streamlit Secrets (for deployed app), env var, or sidebar input
secret_key = ""
try:
    secret_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    secret_key = ""

env_key = os.environ.get("GEMINI_API_KEY", "")
default_key = secret_key or env_key

if default_key:
    api_key = default_key
else:
    api_key = st.sidebar.text_input(
        "Gemini API Key",
        value="",
        type="password",
        help="Wird lokal in deiner Sitzung verwendet. Alternativ als Umgebungsvariable GEMINI_API_KEY setzen.",
    )

bundesland = st.sidebar.selectbox(
    "Bundesland",
    [
        "Hessen", "Baden-Württemberg", "Bayern", "Berlin", "Brandenburg", "Bremen",
        "Hamburg", "Mecklenburg-Vorpommern", "Niedersachsen", "Nordrhein-Westfalen",
        "Rheinland-Pfalz", "Saarland", "Sachsen", "Sachsen-Anhalt", "Schleswig-Holstein", "Thüringen",
    ],
)

klasse = st.sidebar.selectbox(
    "Klassenstufe",
    ["Klasse 5", "Klasse 6", "Klasse 7", "Klasse 8", "Klasse 9", "Klasse 10", "Oberstufe (E/Q-Phase)"],
)

subject = st.sidebar.selectbox(
    "Schulfach",
    [
        "Deutsch", "Mathematik", "Englisch", "Französisch", "Spanisch", "Latein",
        "Biologie", "Chemie", "Physik", "Informatik",
        "Geschichte", "Erdkunde / Geographie", "Politik & Wirtschaft / Sozialkunde",
        "Ethik / Philosophie", "Religion", "Kunst", "Musik", "Sport (Theorie)",
    ],
)

operator = st.sidebar.selectbox(
    "Operator (Anforderungsbereich)",
    list(OPERATOR_INFO.keys()),
)

st.sidebar.divider()
st.sidebar.info(f"**Operator-Tipp:**\n\n{OPERATOR_INFO[operator]}")

client = get_client(api_key)

# --- HEADER ---
st.markdown(
    """
    <div class="main-header">
        <h1>🎓 Schul-KI Deutschland</h1>
        <p>Dein NotebookLM für die Schule: Eigene Quellen hochladen, verstehen &amp; Klausuren mit Operatoren (AFB I–III) trainieren</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="badge-row">
        <span class="badge">📍 {bundesland}</span>
        <span class="badge">🎒 {klasse}</span>
        <span class="badge">📚 {subject}</span>
        <span class="badge">🎯 {operator}</span>
        <span class="badge">📎 {len(st.session_state['sources'])} Quellen geladen</span>
    </div>
    """,
    unsafe_allow_html=True,
)

if not client:
    st.warning("Bitte gib links in der Seitenleiste deinen **Gemini API Key** ein, um die KI-Funktionen zu nutzen.")

# --- TABS ---
tab_sources, tab_chat, tab_trainer, tab_studio, tab_progress = st.tabs([
    "📚 Quellen",
    "💬 Quellen-Chat",
    "🎓 Klausur-Trainer",
    "✨ Lern-Studio",
    "📊 Lernfortschritt",
])

# --- TAB 1: SOURCES (NotebookLM-Style) ---
with tab_sources:
    st.subheader("📚 Deine Lernquellen (PDFs, Mitschriften, Buchtexte)")
    st.caption("Lade Arbeitsblätter, PDFs oder eigene Notizen hoch. Alle KI-Antworten, Quizze und Klausurfragen beziehen sich auf deine Quellen.")

    col_u1, col_u2 = st.columns(2)
    with col_u1:
        uploaded_files = st.file_uploader(
            "Dateien hochladen (.pdf, .txt, .md)",
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
        )
        if uploaded_files:
            existing_names = {s["name"] for s in st.session_state["sources"]}
            added = 0
            for f in uploaded_files:
                if f.name not in existing_names:
                    if f.name.lower().endswith(".pdf"):
                        st.session_state["sources"].append({
                            "name": f.name,
                            "type": "pdf",
                            "content": f.read(),
                        })
                    else:
                        st.session_state["sources"].append({
                            "name": f.name,
                            "type": "text",
                            "content": f.read().decode("utf-8", errors="replace"),
                        })
                    added += 1
            if added:
                st.success(f"{added} neue Quelle(n) hinzugefügt!")
                st.rerun()

    with col_u2:
        note_title = st.text_input("Titel der Notiz:", placeholder="z.B. Hefteintrag Weimarer Republik")
        note_text = st.text_area("Text / Mitschrift direkt einfügen:", height=120, placeholder="Füge hier deinen Text aus dem Unterricht ein...")
        if st.button("➕ Notiz als Quelle speichern", use_container_width=True):
            if note_title.strip() and note_text.strip():
                st.session_state["sources"].append({
                    "name": note_title.strip(),
                    "type": "text",
                    "content": note_text.strip(),
                })
                st.success(f"Quelle '{note_title.strip()}' gespeichert!")
                st.rerun()
            else:
                st.warning("Bitte Titel und Text eingeben.")

    st.divider()
    st.markdown("### Aktive Quellen")
    if not st.session_state["sources"]:
        st.info("Noch keine Quellen hochgeladen. Du kannst trotzdem schon den **Klausur-Trainer** nutzen oder hier Material hinzufügen.")
    else:
        for i, src in enumerate(st.session_state["sources"]):
            c1, c2 = st.columns([5, 1])
            icon = "📄" if src["type"] == "pdf" else "📝"
            c1.write(f"{icon} **{src['name']}**")
            if c2.button("🗑️ Entfernen", key=f"del_src_{i}"):
                st.session_state["sources"].pop(i)
                st.rerun()

# --- TAB 2: SOURCE-GROUNDED CHAT ---
with tab_chat:
    st.subheader("💬 Quellen-Chat (NotebookLM-Modus)")
    st.caption("Stelle Fragen zu deinen hochgeladenen Quellen. Die KI antwortet gezielt auf Basis deines Materials und nennt die Quelle.")

    for msg in st.session_state["chat_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_q = st.chat_input("Frage zu deinen Lernquellen stellen...")
    if user_q:
        if not client:
            st.error("Bitte zuerst einen Gemini API Key in der Seitenleiste eingeben.")
        else:
            st.session_state["chat_messages"].append({"role": "user", "content": user_q})
            with st.chat_message("user"):
                st.markdown(user_q)

            with st.chat_message("assistant"):
                with st.spinner("Durchsuche deine Quellen..."):
                    try:
                        chat_prompt = f"""
                        Du bist ein hilfreicher deutscher Lern-Assistent für {subject} ({klasse}, {bundesland}).
                        Beantworte die folgende Schülerfrage präzise und verständlich.
                        WICHTIG: Wenn Quellen hochgeladen wurden, stütze deine Antwort primär auf diese Quellen und nenne jeweils die Quelle (z. B. [Quelle 1]).
                        Wenn etwas nicht in den Quellen steht, sage das ehrlich.

                        Frage: {user_q}
                        """
                        answer = generate_with_sources(client, chat_prompt)
                        st.markdown(answer)
                        st.session_state["chat_messages"].append({"role": "assistant", "content": answer})
                    except Exception as e:
                        st.error(f"Fehler im Chat: {e}")

# --- TAB 3: EXAM TRAINER ---
with tab_trainer:
    st.subheader("🎓 Klausur- & Klassenarbeitstrainer")
    col_q1, col_q2 = st.columns([3, 1])
    with col_q1:
        topic = st.text_input(
            "Thema im Unterricht (optional, wenn Quellen geladen sind):",
            value="Aktuelles Unterrichtsthema",
            placeholder="z.B. Weimarer Republik, Photosynthese, Gedichtanalyse...",
        )
    with col_q2:
        st.write("")
        st.write("")
        if st.button("🎲 Übungsfrage generieren", use_container_width=True, disabled=not client):
            with st.spinner("Erstelle Prüfungsfrage..."):
                try:
                    q_prompt = f"""
                    Erstelle eine realistische Prüfungsfrage für das Fach {subject} ({klasse}, Bundesland {bundesland}) zum Thema '{topic}'.
                    Wenn Lernquellen vorhanden sind, beziehe die Frage direkt auf diese Quellen!
                    Die Frage MUSS zwingend den Operator '{operator}' verwenden und dem deutschen Lehrplan entsprechen.
                    Gib NUR die Aufgabenstellung aus, ohne Lösung.
                    """
                    st.session_state["generated_q"] = generate_with_sources(client, q_prompt)
                    st.session_state["hint_text"] = ""
                    st.session_state["sample_solution"] = ""
                except Exception as e:
                    st.error(f"Fehler beim Generieren der Frage: {e}")

    default_q = st.session_state["generated_q"] or f"Bearbeite eine Aufgabe zum Thema '{topic}' mit dem Operator: {operator}"
    question = st.text_area("Aufgabenstellung:", value=default_q, height=100)

    col_help1, col_help2 = st.columns(2)
    with col_help1:
        if st.button("💡 Tipp anzeigen (ohne Lösung)", use_container_width=True, disabled=not client):
            with st.spinner("Erstelle Hilfestellung..."):
                try:
                    hint_prompt = f"""
                    Gib einem Schüler ({klasse}, {subject}) einen kurzen, hilfreichen Denkanstoß (2-3 Stichpunkte) für folgende Aufgabe, OHNE die Lösung zu verraten:
                    Aufgabe: {question}
                    Operator: {operator}
                    """
                    st.session_state["hint_text"] = generate_with_sources(client, hint_prompt)
                except Exception as e:
                    st.error(f"Fehler beim Erstellen des Tipps: {e}")

    with col_help2:
        if st.button("📖 Musterlösung anzeigen", use_container_width=True, disabled=not client):
            with st.spinner("Erstelle Musterlösung..."):
                try:
                    sol_prompt = f"""
                    Erstelle eine sehr gute Musterlösung (Note 1) für {subject} ({klasse}, {bundesland}):
                    Aufgabe: {question}
                    Operator: {operator}
                    Strukturiere die Lösung klar und verständlich.
                    """
                    st.session_state["sample_solution"] = generate_with_sources(client, sol_prompt)
                except Exception as e:
                    st.error(f"Fehler beim Erstellen der Musterlösung: {e}")

    if st.session_state["hint_text"]:
        st.info(f"**💡 Tipp:**\n\n{st.session_state['hint_text']}")

    if st.session_state["sample_solution"]:
        with st.expander("📖 Musterlösung ansehen", expanded=True):
            st.markdown(st.session_state["sample_solution"])

    student_answer = st.text_area(
        "Deine Antwort:",
        height=200,
        placeholder="Schreibe hier deine vollständige Antwort wie in einer Klassenarbeit oder Klausur...",
    )

    if st.button("✅ Antwort wie ein Lehrer bewerten", type="primary", disabled=not client):
        if not student_answer.strip():
            st.warning("Bitte schreibe zuerst eine Antwort in das Textfeld!")
        else:
            with st.spinner("Lehrer-KI korrigiert deine Antwort..."):
                try:
                    eval_prompt = f"""
                    Du bist ein erfahrener, fairer aber strenger Lehrer in {bundesland} für das Fach {subject} ({klasse}).
                    Aufgabenstellung: {question}
                    Geforderter Operator: {operator}
                    Schülerantwort: {student_answer}

                    Bewerte die Antwort nach deutschen Schulstandards (Anforderungsbereiche AFB I, II, III):
                    1. **Schulnote (1 bis 6)** (bei Oberstufe auch Notenpunkte 00–15 angeben).
                    2. **Operatoren-Check:** Wurde der Operator '{operator}' genau erfüllt?
                    3. **Was war gut:** 2 kurze Stichpunkte.
                    4. **Was hat gefehlt / Verbesserungstipp:** 2 kurze Stichpunkte, wie der Schüler beim nächsten Mal eine 1 bekommt.
                    """
                    feedback = generate_with_sources(client, eval_prompt)
                    st.success("Korrektur abgeschlossen:")
                    st.markdown(feedback)

                    st.session_state["history"].insert(0, {
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "subject": subject,
                        "topic": topic,
                        "operator": operator,
                        "question": question,
                        "feedback": feedback,
                    })
                except Exception as e:
                    st.error(f"Fehler bei der Bewertung: {e}")

# --- TAB 4: LERN-STUDIO (NotebookLM Studio) ---
with tab_studio:
    st.subheader("✨ Lern-Studio (aus deinen Quellen generieren)")
    st.caption("Erstelle mit einem Klick Lernzettel, Karteikarten oder ein komplettes Arbeitsblatt aus deinen Quellen.")

    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        if st.button("📝 Lernzettel / Zusammenfassung", use_container_width=True, disabled=not client):
            with st.spinner("Erstelle Lernzettel..."):
                try:
                    p = f"Erstelle einen übersichtlichen, strukturierten Lernzettel für {subject} ({klasse}, {bundesland}) auf Basis der Quellen (mit wichtigsten Begriffen, Zusammenhängen und Merksätzen)."
                    st.session_state["studio_output"] = generate_with_sources(client, p)
                except Exception as e:
                    st.error(f"Fehler: {e}")

    with col_s2:
        if st.button("🃏 5 Karteikarten / Quiz", use_container_width=True, disabled=not client):
            with st.spinner("Erstelle Karteikarten..."):
                try:
                    p = f"Erstelle 5 prüfungsrelevante Karteikarten (Frage + knappe Musterantwort) für {subject} ({klasse}) auf Basis der Quellen."
                    st.session_state["studio_output"] = generate_with_sources(client, p)
                except Exception as e:
                    st.error(f"Fehler: {e}")

    with col_s3:
        if st.button("📄 Arbeitsblatt (AFB I–III)", use_container_width=True, disabled=not client):
            with st.spinner("Erstelle Arbeitsblatt..."):
                try:
                    p = f"Erstelle ein deutsches Schul-Arbeitsblatt für {subject} ({klasse}, {bundesland}) auf Basis der Quellen mit 3 Aufgaben (AFB I leicht, AFB II mittel, AFB III schwer) und einem kurzen Erwartungshorizont."
                    st.session_state["studio_output"] = generate_with_sources(client, p)
                except Exception as e:
                    st.error(f"Fehler: {e}")

    if st.session_state["studio_output"]:
        st.divider()
        st.markdown(st.session_state["studio_output"])
        st.download_button(
            "📥 Ergebnis als Textdatei speichern",
            data=st.session_state["studio_output"].encode("utf-8"),
            file_name=f"SchulKI_Studio_{subject}.txt",
            mime="text/plain",
        )

# --- TAB 5: PROGRESS TRACKER ---
with tab_progress:
    st.subheader("📊 Dein Lernfortschritt in dieser Sitzung")
    history = st.session_state["history"]

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Bearbeitete Aufgaben", len(history))
    col_m2.metric("Geladene Quellen", len(st.session_state["sources"]))
    col_m3.metric("Aktuelles Niveau", operator.split("(")[-1].replace(")", ""))

    if not history:
        st.info("Du hast noch keine Aufgaben bewerten lassen. Starte im Tab **🎓 Klausur-Trainer**!")
    else:
        for idx, item in enumerate(history, start=1):
            with st.expander(f"#{idx} | {item['time']} – {item['subject']} ({item['topic']})"):
                st.markdown(f"**Operator:** {item['operator']}")
                st.markdown(f"**Aufgabe:** {item['question']}")
                st.divider()
                st.markdown(item["feedback"])

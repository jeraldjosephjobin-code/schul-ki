import html
import os
import random
import re
import secrets
import string
import time
from datetime import datetime
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Note1AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CUSTOM CSS ---
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #2563eb 0%, #3b82f6 50%, #60a5fa 100%);
        padding: 1.6rem 2rem;
        border-radius: 0 0 24px 24px;
        color: white;
        margin-bottom: 1.2rem;
        box-shadow: 0 8px 24px rgba(37, 99, 235, 0.18);
    }
    .main-header h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.5px;
    }
    .main-header p {
        margin: 0.4rem 0 0 0;
        opacity: 0.95;
        font-size: 1rem;
    }
    .feature-card {
        border-radius: 18px;
        padding: 1.1rem 1.2rem;
        margin-bottom: 0.8rem;
        border: 1px solid rgba(0,0,0,0.05);
        box-shadow: 0 4px 14px rgba(0,0,0,0.04);
    }
    .card-blue { background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); }
    .card-purple { background: linear-gradient(135deg, #f5f3ff 0%, #ede9fe 100%); }
    .card-green { background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%); }
    .card-pink { background: linear-gradient(135deg, #fdf2f8 0%, #fce7f3 100%); }
    .feature-card h3 {
        margin: 0 0 0.25rem 0;
        font-size: 1.05rem;
        font-weight: 700;
        color: #1e293b;
    }
    .feature-card p {
        margin: 0;
        font-size: 0.85rem;
        color: #475569;
    }
    .streak-banner {
        background: linear-gradient(135deg, #fff7ed 0%, #ffedd5 100%);
        border: 1px solid #fed7aa;
        border-radius: 16px;
        padding: 0.9rem 1.2rem;
        margin: 0.5rem 0 1.2rem 0;
        display: flex;
        justify-content: space-between;
        align-items: center;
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

# --- FULL UI TRANSLATIONS ---
TRANSLATIONS = {
    "Deutsch": {
        "subtitle": "Dein KI-Lernstudio für deutsche Schulen: Quellen hochladen, verstehen & Klausuren mit Operatoren (AFB I–III) trainieren",
        "settings": "⚙️ Einstellungen",
        "language": "🌍 Sprache",
        "subject": "Schulfach",
        "operator": "Operator (Anforderungsbereich)",
        "privacy_title": "🔒 Datenschutz (DSGVO)",
        "privacy_text": "• Keine Datenbank: Alle Daten bleiben nur temporär in dieser Sitzung.\n• Bitte keine echten Namen oder persönlichen Daten hochladen.\n• Anfragen werden zur KI-Verarbeitung an die Google Gemini API gesendet.",
        "delete_data": "🗑️ Alle Sitzungsdaten löschen",
        "deleted_msg": "Alle Sitzungsdaten gelöscht!",
        "api_warning": "KI ist offline: Bitte `GEMINI_API_KEY` in den Streamlit Secrets oder als Umgebungsvariable setzen.",
        "sources_loaded": "Quellen geladen",
        "tabs": ["📚 Quellen", "💬 Quellen-Chat", "🎓 Klausur-Trainer", "✨ Lern-Studio", "👥 Lerngruppe", "💬 Messenger", "📊 Fortschritt"],
        "sources_title": "📚 Deine Lernquellen (PDFs, Mitschriften, Buchtexte)",
        "sources_desc": "Lade Arbeitsblätter, PDFs oder eigene Notizen hoch. Alle KI-Antworten, Quizze und Klausurfragen beziehen sich auf deine Quellen.",
        "upload_label": "Dateien hochladen (.pdf, .txt, .md)",
        "note_title": "Titel der Notiz:",
        "note_text": "Text / Mitschrift direkt einfügen:",
        "save_note": "➕ Notiz als Quelle speichern",
        "active_sources": "Aktive Quellen",
        "no_sources": "Noch keine Quellen hochgeladen. Du kannst trotzdem schon den Klausur-Trainer nutzen oder hier Material hinzufügen.",
        "remove": "🗑️ Entfernen",
        "chat_title": "💬 Quellen-Chat (NotebookLM-Modus)",
        "chat_desc": "Stelle Fragen zu deinen hochgeladenen Quellen. Die KI antwortet gezielt auf Basis deines Materials.",
        "chat_input": "Frage zu deinen Lernquellen stellen...",
        "trainer_title": "🎓 Klausur- & Klassenarbeitstrainer",
        "trainer_upload": "📄 Optional: Aufgabenblatt oder Buchseite hochladen (.pdf, .png, .jpg, .txt)",
        "photo_tip": "🔒 Tipp: Decke deinen Namen auf Klausur-Fotos vor dem Hochladen ab.",
        "analyze_exam_btn": "🔍 Geschriebene Klausur & Fehler analysieren",
        "analyze_exam_need_file": "Bitte lade zuerst ein Foto oder PDF deiner geschriebenen Klausur hoch!",
        "topic_label": "Thema im Unterricht:",
        "gen_q": "🎲 Übungsfrage generieren",
        "question_label": "Aufgabenstellung:",
        "hint_btn": "💡 Tipp anzeigen (ohne Lösung)",
        "sol_btn": "📖 Musterlösung anzeigen",
        "answer_label": "Deine Antwort:",
        "answer_ph": "Schreibe hier deine vollständige Antwort...",
        "grade_btn": "✅ Antwort wie ein Lehrer bewerten",
        "empty_answer_warn": "Bitte schreibe zuerst eine Antwort in das Textfeld!",
        "studio_title": "✨ Lern-Studio (aus deinen Quellen generieren)",
        "studio_desc": "Erstelle mit einem Klick Lernzettel, Karteikarten oder ein Arbeitsblatt aus deinen Quellen.",
        "notes_btn": "📝 Lernzettel / Zusammenfassung",
        "cards_btn": "🃏 5 Karteikarten / Quiz",
        "ws_btn": "📄 Arbeitsblatt (AFB I–III)",
        "download_btn": "📥 Ergebnis speichern",
        "progress_title": "📊 Dein Lernfortschritt",
        "m_tasks": "Bearbeitete Aufgaben",
        "m_sources": "Geladene Quellen",
        "m_level": "Aktuelles Niveau",
        "no_history": "Noch keine Aufgaben bewertet. Starte im Klausur-Trainer!",
        "room_title": "👥 Lerngruppe",
        "room_desc": "Teile einen Raum-Code mit Freunden, um zusammen zu lernen. Starte eine Nachricht mit `@AI`, um Note1AI zu fragen!",
        "new_room": "🎲 Neuer Raum",
        "refresh": "🔄 Aktualisieren",
        "call_btn": "📞 Video/Sprach-Anruf",
        "room_input": "Nachricht an deine Lerngruppe (nutze @AI für Note1AI)...",
    },
    "English": {
        "subtitle": "Your AI Study Studio for German Schools: Upload sources, understand topics & practice exams with Operatoren (AFB I–III)",
        "settings": "⚙️ Settings",
        "language": "🌍 Language",
        "subject": "School Subject",
        "operator": "Operator (Exam Level)",
        "privacy_title": "🔒 Privacy (GDPR / DSGVO)",
        "privacy_text": "• No database: All data stays temporarily in this session only.\n• Please do not upload real names or personal data.\n• Requests are processed via the Google Gemini API.",
        "delete_data": "🗑️ Delete All Session Data",
        "deleted_msg": "All session data deleted!",
        "api_warning": "AI is offline: Please set `GEMINI_API_KEY` in Streamlit Secrets or your environment.",
        "sources_loaded": "Sources loaded",
        "tabs": ["📚 Sources", "💬 Source Chat", "🎓 Exam Trainer", "✨ Study Studio", "👥 Study Room", "💬 Messenger", "📊 Progress"],
        "sources_title": "📚 Your Study Sources (PDFs, Notes, Textbook excerpts)",
        "sources_desc": "Upload worksheets, PDFs, or your own notes. All AI answers, quizzes, and exam questions are grounded in your sources.",
        "upload_label": "Upload files (.pdf, .txt, .md)",
        "note_title": "Note title:",
        "note_text": "Paste text / class notes:",
        "save_note": "➕ Save note as source",
        "active_sources": "Active Sources",
        "no_sources": "No sources uploaded yet. You can still use the Exam Trainer or add study material here.",
        "remove": "🗑️ Remove",
        "chat_title": "💬 Source Chat (NotebookLM Mode)",
        "chat_desc": "Ask questions about your uploaded sources. The AI answers based on your material.",
        "chat_input": "Ask a question about your study sources...",
        "trainer_title": "🎓 Exam & Classwork Trainer",
        "trainer_upload": "📄 Optional: Upload question paper or textbook page (.pdf, .png, .jpg, .txt)",
        "photo_tip": "🔒 Tip: Cover or crop your name on exam photos before uploading.",
        "analyze_exam_btn": "🔍 Analyze My Graded Exam & Mistakes",
        "analyze_exam_need_file": "Please upload a photo or PDF of your exam paper first!",
        "topic_label": "Lesson topic:",
        "gen_q": "🎲 Generate Practice Question",
        "question_label": "Question / Task:",
        "hint_btn": "💡 Show Hint (no spoiler)",
        "sol_btn": "📖 Show Model Answer",
        "answer_label": "Your Answer:",
        "answer_ph": "Write your complete answer here...",
        "grade_btn": "✅ Grade Like a German Teacher",
        "empty_answer_warn": "Please write your answer in the text box first!",
        "studio_title": "✨ Study Studio (Generate from your sources)",
        "studio_desc": "Create study guides, flashcards, or a worksheet from your sources in one click.",
        "notes_btn": "📝 Study Guide / Summary",
        "cards_btn": "🃏 5 Flashcards / Quiz",
        "ws_btn": "📄 Worksheet (AFB I–III)",
        "download_btn": "📥 Download Result",
        "progress_title": "📊 Your Learning Progress",
        "m_tasks": "Completed Tasks",
        "m_sources": "Loaded Sources",
        "m_level": "Current Level",
        "no_history": "No graded tasks yet. Start in the Exam Trainer!",
        "room_title": "👥 Study Room",
        "room_desc": "Share a Room Code with friends to study together. Start a message with `@AI` to ask Note1AI!",
        "new_room": "🎲 New Room",
        "refresh": "🔄 Refresh",
        "call_btn": "📞 Video/Voice Call",
        "room_input": "Message your study group (use @AI to ask Note1AI)...",
    },
    "Türkçe (Türkisch)": {
        "subtitle": "Alman Okulları için Yapay Zeka Çalışma Stüdyosu: Kaynak yükle, konuları anla ve Operatoren (AFB I–III) ile sınavlara hazırlan",
        "settings": "⚙️ Ayarlar",
        "language": "🌍 Dil",
        "subject": "Ders",
        "operator": "Operatör (Sınav Seviyesi)",
        "privacy_title": "🔒 Gizlilik (DSGVO)",
        "privacy_text": "• Veritabanı yok: Tüm veriler sadece bu oturumda geçici olarak tutulur.\n• Lütfen gerçek isim veya kişisel veri yüklemeyin.\n• İstekler Google Gemini API üzerinden işlenir.",
        "delete_data": "🗑️ Tüm Oturum Verilerini Sil",
        "deleted_msg": "Tüm oturum verileri silindi!",
        "api_warning": "Yapay zeka çevrimdışı: Lütfen Streamlit Secrets veya ortam değişkeni olarak `GEMINI_API_KEY` ekleyin.",
        "sources_loaded": "Kaynak yüklendi",
        "tabs": ["📚 Kaynaklar", "💬 Kaynak Sohbeti", "🎓 Sınav Koçu", "✨ Çalışma Stüdyosu", "👥 Çalışma Odası", "💬 Mesajlar", "📊 İlerleme"],
        "sources_title": "📚 Ders Kaynakların (PDF, Notlar, Kitap Metinleri)",
        "sources_desc": "Çalışma kağıtları, PDF'ler veya kendi notlarını yükle. Tüm yanıtlar ve sorular kaynaklarına göre hazırlanır.",
        "upload_label": "Dosya yükle (.pdf, .txt, .md)",
        "note_title": "Not başlığı:",
        "note_text": "Metin / ders notu yapıştır:",
        "save_note": "➕ Notu kaynak olarak kaydet",
        "active_sources": "Aktif Kaynaklar",
        "no_sources": "Henüz kaynak yüklenmedi. Yine de Sınav Koçu'nu kullanabilir veya buradan materyal ekleyebilirsin.",
        "remove": "🗑️ Kaldır",
        "chat_title": "💬 Kaynak Sohbeti (NotebookLM Modu)",
        "chat_desc": "Yüklediğin kaynaklar hakkında sorular sor.",
        "chat_input": "Kaynaklarınla ilgili bir soru sor...",
        "trainer_title": "🎓 Sınav ve Yazılı Koçu",
        "trainer_upload": "📄 İsteğe bağlı: Soru kağıdı veya kitap sayfası yükle (.pdf, .png, .jpg, .txt)",
        "photo_tip": "🔒 İpucu: Yüklemeden önce sınav kağıdındaki adını kapat veya kırp.",
        "analyze_exam_btn": "🔍 Sınav Kağıdımı ve Hatalarımı Analiz Et",
        "analyze_exam_need_file": "Lütfen önce sınav kağıdının fotoğrafını veya PDF'ini yükle!",
        "topic_label": "Ders konusu:",
        "gen_q": "🎲 Örnek Soru Üret",
        "question_label": "Soru / Görev:",
        "hint_btn": "💡 İpucu Göster",
        "sol_btn": "📖 Örnek Çözümü Göster",
        "answer_label": "Cevabın:",
        "answer_ph": "Cevabını buraya yaz...",
        "grade_btn": "✅ Alman Öğretmen Gibi Puanla",
        "empty_answer_warn": "Lütfen önce metin kutusuna cevabını yaz!",
        "studio_title": "✨ Çalışma Stüdyosu",
        "studio_desc": "Tek tıkla özet, bilgi kartları veya çalışma kağıdı oluştur.",
        "notes_btn": "📝 Ders Özeti",
        "cards_btn": "🃏 5 Bilgi Kartı / Quiz",
        "ws_btn": "📄 Çalışma Kağıdı (AFB I–III)",
        "download_btn": "📥 Sonucu İndir",
        "progress_title": "📊 Öğrenme İlerlemen",
        "m_tasks": "Tamamlanan Görevler",
        "m_sources": "Yüklenen Kaynaklar",
        "m_level": "Mevcut Seviye",
        "no_history": "Henüz puanlanmış görev yok. Sınav Koçu'ndan başla!",
    },
    "Français (Französisch)": {
        "subtitle": "Votre studio d'étude IA pour les écoles allemandes : importez vos cours, comprenez et entraînez-vous aux examens (AFB I–III)",
        "settings": "⚙️ Paramètres",
        "language": "🌍 Langue",
        "subject": "Matière",
        "operator": "Opérateur (Niveau)",
        "privacy_title": "🔒 Confidentialité (RGPD / DSGVO)",
        "privacy_text": "• Aucune base de données : tout reste temporaire dans cette session.\n• Ne publiez pas de vrais noms ou données personnelles.\n• Les requêtes sont traitées via l'API Google Gemini.",
        "delete_data": "🗑️ Supprimer toutes les données",
        "deleted_msg": "Données de session supprimées !",
        "api_warning": "IA hors ligne : veuillez définir `GEMINI_API_KEY` dans Streamlit Secrets ou votre environnement.",
        "sources_loaded": "Sources chargées",
        "tabs": ["📚 Sources", "💬 Chat Sources", "🎓 Entraîneur d'Examen", "✨ Studio d'Étude", "👥 Groupe d'Étude", "💬 Messenger", "📊 Progrès"],
        "sources_title": "📚 Vos sources d'étude (PDF, notes, manuels)",
        "sources_desc": "Importez des fiches, PDF ou notes. Les réponses et exercices s'appuient sur vos sources.",
        "upload_label": "Importer des fichiers (.pdf, .txt, .md)",
        "note_title": "Titre de la note :",
        "note_text": "Coller du texte / des notes :",
        "save_note": "➕ Enregistrer la note",
        "active_sources": "Sources actives",
        "no_sources": "Aucune source importée. Vous pouvez quand même utiliser l'Entraîneur d'Examen.",
        "remove": "🗑️ Supprimer",
        "chat_title": "💬 Chat Sources (Mode NotebookLM)",
        "chat_desc": "Posez des questions sur vos sources importées.",
        "chat_input": "Posez une question sur vos cours...",
        "trainer_title": "🎓 Entraîneur d'Examen",
        "trainer_upload": "📄 Optionnel : Importer une feuille d'examen ou page (.pdf, .png, .jpg, .txt)",
        "photo_tip": "🔒 Conseil : Masquez votre nom sur les photos d'examen avant l'envoi.",
        "analyze_exam_btn": "🔍 Analyser mon examen et mes erreurs",
        "analyze_exam_need_file": "Veuillez d'abord importer une photo ou un PDF de votre examen !",
        "topic_label": "Sujet du cours :",
        "gen_q": "🎲 Générer une question",
        "question_label": "Question / Consigne :",
        "hint_btn": "💡 Afficher un indice",
        "sol_btn": "📖 Afficher le corrigé",
        "answer_label": "Votre réponse :",
        "answer_ph": "Écrivez votre réponse complète ici...",
        "grade_btn": "✅ Noter comme un prof allemand",
        "empty_answer_warn": "Veuillez d'abord écrire votre réponse !",
        "studio_title": "✨ Studio d'Étude",
        "studio_desc": "Créez fiches de révision, flashcards ou devoirs en un clic.",
        "notes_btn": "📝 Fiche de révision",
        "cards_btn": "🃏 5 Flashcards / Quiz",
        "ws_btn": "📄 Feuille d'exercices (AFB I–III)",
        "download_btn": "📥 Télécharger",
        "progress_title": "📊 Votre progression",
        "m_tasks": "Exercices terminés",
        "m_sources": "Sources chargées",
        "m_level": "Niveau actuel",
        "no_history": "Aucun exercice noté pour l'instant.",
    },
    "Español (Spanisch)": {
        "subtitle": "Tu estudio de aprendizaje IA para escuelas alemanas: sube apuntes, comprende temas y practica exámenes (AFB I–III)",
        "settings": "⚙️ Ajustes",
        "language": "🌍 Idioma",
        "subject": "Asignatura",
        "operator": "Operador (Nivel)",
        "privacy_title": "🔒 Privacidad (RGPD / DSGVO)",
        "privacy_text": "• Sin base de datos: todo se guarda solo temporalmente en esta sesión.\n• No subas nombres reales ni datos personales.\n• Las consultas se procesan con la API de Google Gemini.",
        "delete_data": "🗑️ Borrar datos de la sesión",
        "deleted_msg": "¡Datos de la sesión borrados!",
        "api_warning": "IA sin conexión: configura `GEMINI_API_KEY` en Streamlit Secrets o en tu entorno.",
        "sources_loaded": "Fuentes cargadas",
        "tabs": ["📚 Fuentes", "💬 Chat de Fuentes", "🎓 Entrenador de Examen", "✨ Estudio", "👥 Grupo de Estudio", "💬 Messenger", "📊 Progreso"],
        "sources_title": "📚 Tus fuentes de estudio (PDF, apuntes, libros)",
        "sources_desc": "Sube hojas de trabajo, PDF o apuntes. La IA responderá basándose en tus fuentes.",
        "upload_label": "Subir archivos (.pdf, .txt, .md)",
        "note_title": "Título de la nota:",
        "note_text": "Pegar texto / apuntes:",
        "save_note": "➕ Guardar nota",
        "active_sources": "Fuentes activas",
        "no_sources": "Aún no hay fuentes. Igual puedes usar el Entrenador de Examen.",
        "remove": "🗑️ Quitar",
        "chat_title": "💬 Chat de Fuentes (Modo NotebookLM)",
        "chat_desc": "Haz preguntas sobre tus fuentes subidas.",
        "chat_input": "Haz una pregunta sobre tus apuntes...",
        "trainer_title": "🎓 Entrenador de Exámenes",
        "trainer_upload": "📄 Opcional: Subir examen o página del libro (.pdf, .png, .jpg, .txt)",
        "photo_tip": "🔒 Consejo: Tapa o recorta tu nombre en las fotos antes de subirlas.",
        "analyze_exam_btn": "🔍 Analizar mi examen y errores",
        "analyze_exam_need_file": "¡Sube primero una foto o PDF de tu examen!",
        "topic_label": "Tema de la clase:",
        "gen_q": "🎲 Generar pregunta",
        "question_label": "Pregunta / Tarea:",
        "hint_btn": "💡 Ver pista",
        "sol_btn": "📖 Ver solución modelo",
        "answer_label": "Tu respuesta:",
        "answer_ph": "Escribe tu respuesta completa aquí...",
        "grade_btn": "✅ Calificar como profesor alemán",
        "empty_answer_warn": "¡Escribe primero tu respuesta!",
        "studio_title": "✨ Estudio de Aprendizaje",
        "studio_desc": "Crea resúmenes, tarjetas o fichas en un clic.",
        "notes_btn": "📝 Resumen / Guía",
        "cards_btn": "🃏 5 Tarjetas / Quiz",
        "ws_btn": "📄 Hoja de trabajo (AFB I–III)",
        "download_btn": "📥 Descargar",
        "progress_title": "📊 Tu progreso",
        "m_tasks": "Tareas completadas",
        "m_sources": "Fuentes cargadas",
        "m_level": "Nivel actual",
        "no_history": "Aún no hay tareas calificadas.",
    },
    "Polski (Polnisch)": {
        "subtitle": "Twoje studio nauki AI dla niemieckich szkół: wgrywaj notatki, rozumiej tematy i ćwicz egzaminy (AFB I–III)",
        "settings": "⚙️ Ustawienia",
        "language": "🌍 Język",
        "subject": "Przedmiot",
        "operator": "Operator (Poziom)",
        "privacy_title": "🔒 Prywatność (RODO / DSGVO)",
        "privacy_text": "• Brak bazy danych: dane są tylko tymczasowo w tej sesji.\n• Nie wgrywaj prawdziwych imion ani danych osobowych.\n• Zapytania są przetwarzane przez Google Gemini API.",
        "delete_data": "🗑️ Usuń dane sesji",
        "deleted_msg": "Dane sesji usunięte!",
        "api_warning": "AI offline: ustaw `GEMINI_API_KEY` w Streamlit Secrets lub zmiennych środowiskowych.",
        "sources_loaded": "Źródła",
        "tabs": ["📚 Źródła", "💬 Czat ze Źródłami", "🎓 Trener Egzaminów", "✨ Studio Nauki", "👥 Grupa Nauki", "💬 Messenger", "📊 Postępy"],
        "sources_title": "📚 Twoje materiały (PDF, notatki, podręczniki)",
        "sources_desc": "Wgraj karty pracy, PDF-y lub notatki.",
        "upload_label": "Wgraj pliki (.pdf, .txt, .md)",
        "note_title": "Tytuł notatki:",
        "note_text": "Wklej tekst / notatki:",
        "save_note": "➕ Zapisz notatkę",
        "active_sources": "Aktywne źródła",
        "no_sources": "Brak źródeł. Nadal możesz korzystać z Trenera Egzaminów.",
        "remove": "🗑️ Usuń",
        "chat_title": "💬 Czat ze Źródłami (Tryb NotebookLM)",
        "chat_desc": "Zadawaj pytania na temat swoich materiałów.",
        "chat_input": "Zadaj pytanie o swoje materiały...",
        "trainer_title": "🎓 Trener Egzaminów",
        "trainer_upload": "📄 Opcjonalnie: Wgraj arkusz lub stronę (.pdf, .png, .jpg, .txt)",
        "photo_tip": "🔒 Wskazówka: Zakryj swoje imię na zdjęciu przed wgraniem.",
        "analyze_exam_btn": "🔍 Przeanalizuj mój egzamin i błędy",
        "analyze_exam_need_file": "Najpierw wgraj zdjęcie lub PDF swojego egzaminu!",
        "topic_label": "Temat lekcji:",
        "gen_q": "🎲 Wygeneruj pytanie",
        "question_label": "Pytanie / Zadanie:",
        "hint_btn": "💡 Pokaż podpowiedź",
        "sol_btn": "📖 Pokaż wzorcową odpowiedź",
        "answer_label": "Twoja odpowiedź:",
        "answer_ph": "Napisz swoją pełną odpowiedź tutaj...",
        "grade_btn": "✅ Oceń jak niemiecki nauczyciel",
        "empty_answer_warn": "Najpierw napisz swoją odpowiedź!",
        "studio_title": "✨ Studio Nauki",
        "studio_desc": "Twórz notatki, fiszki lub karty pracy jednym kliknięciem.",
        "notes_btn": "📝 Notatka / Podsumowanie",
        "cards_btn": "🃏 5 Fiszek / Quiz",
        "ws_btn": "📄 Karta pracy (AFB I–III)",
        "download_btn": "📥 Pobierz wynik",
        "progress_title": "📊 Twoje postępy",
        "m_tasks": "Ukończone zadania",
        "m_sources": "Wgrane źródła",
        "m_level": "Aktualny poziom",
        "no_history": "Brak ocenionych zadań.",
    },
    "Українська (Ukrainisch)": {
        "subtitle": "Твоя ШІ-студія навчання для німецьких шкіл: завантажуй конспекти, розумій теми та тренуй іспити (AFB I–III)",
        "settings": "⚙️ Налаштування",
        "language": "🌍 Мова",
        "subject": "Предмет",
        "operator": "Оператор (Рівень)",
        "privacy_title": "🔒 Конфіденційність (DSGVO)",
        "privacy_text": "• Без бази даних: усе зберігається лише тимчасово в цій сесії.\n• Не завантажуйте справжні імена чи особисті дані.\n• Запити обробляються через Google Gemini API.",
        "delete_data": "🗑️ Видалити дані сесії",
        "deleted_msg": "Дані сесії видалено!",
        "api_warning": "ШІ офлайн: додайте `GEMINI_API_KEY` у Streamlit Secrets або змінні середовища.",
        "sources_loaded": "Джерел",
        "tabs": ["📚 Джерела", "💬 Чат з джерелами", "🎓 Тренер іспитів", "✨ Студія навчання", "👥 Група навчання", "💬 Месенджер", "📊 Прогрес"],
        "sources_title": "📚 Твої навчальні матеріали (PDF, конспекти)",
        "sources_desc": "Завантажуй файли або встав нотатки.",
        "upload_label": "Завантажити файли (.pdf, .txt, .md)",
        "note_title": "Назва нотатки:",
        "note_text": "Вставте текст / конспект:",
        "save_note": "➕ Зберегти нотатку",
        "active_sources": "Активні джерела",
        "no_sources": "Джерел ще немає. Можна одразу користуватися Тренером іспитів.",
        "remove": "🗑️ Видалити",
        "chat_title": "💬 Чат з джерелами (Режим NotebookLM)",
        "chat_desc": "Запитуй про свої завантажені матеріали.",
        "chat_input": "Задай питання щодо матеріалів...",
        "trainer_title": "🎓 Тренер іспитів",
        "trainer_upload": "📄 За бажанням: завантажте аркуш іспиту (.pdf, .png, .jpg, .txt)",
        "photo_tip": "🔒 Порада: закрийте своє ім'я на фото перед завантаженням.",
        "analyze_exam_btn": "🔍 Проаналізувати мій іспит і помилки",
        "analyze_exam_need_file": "Спочатку завантажте фото або PDF іспиту!",
        "topic_label": "Тема уроку:",
        "gen_q": "🎲 Згенерувати питання",
        "question_label": "Завдання:",
        "hint_btn": "💡 Показати підказку",
        "sol_btn": "📖 Показати зразок відповіді",
        "answer_label": "Твоя відповідь:",
        "answer_ph": "Напиши повну відповідь тут...",
        "grade_btn": "✅ Оцінити як німецький вчитель",
        "empty_answer_warn": "Спочатку напишіть відповідь!",
        "studio_title": "✨ Студія навчання",
        "studio_desc": "Створюй конспекти, картки або робочі аркуші в один клік.",
        "notes_btn": "📝 Конспект / Підсумок",
        "cards_btn": "🃏 5 Карток / Тест",
        "ws_btn": "📄 Робочий аркуш (AFB I–III)",
        "download_btn": "📥 Завантажити",
        "progress_title": "📊 Твій прогрес",
        "m_tasks": "Виконані завдання",
        "m_sources": "Завантажені джерела",
        "m_level": "Поточний рівень",
        "no_history": "Оцінених завдань ще немає.",
    },
    "Русский (Russisch)": {
        "subtitle": "Твоя ИИ-студия для немецких школ: загружай конспекты, изучай темы и тренируй экзамены (AFB I–III)",
        "settings": "⚙️ Настройки",
        "language": "🌍 Язык",
        "subject": "Предмет",
        "operator": "Оператор (Уровень)",
        "privacy_title": "🔒 Конфиденциальность (DSGVO)",
        "privacy_text": "• Без базы данных: всё хранится только временно в этой сессии.\n• Не загружайте настоящие имена и личные данные.\n• Запросы обрабатываются через Google Gemini API.",
        "delete_data": "🗑️ Удалить данные сессии",
        "deleted_msg": "Данные сессии удалены!",
        "api_warning": "ИИ офлайн: укажите `GEMINI_API_KEY` в Streamlit Secrets или переменных среды.",
        "sources_loaded": "Источников",
        "tabs": ["📚 Источники", "💬 Чат по источникам", "🎓 Тренер экзаменов", "✨ Студия учёбы", "👥 Учебная группа", "💬 Мессенджер", "📊 Прогресс"],
        "sources_title": "📚 Твои учебные материалы (PDF, конспекты)",
        "sources_desc": "Загружай файлы или вставляй заметки.",
        "upload_label": "Загрузить файлы (.pdf, .txt, .md)",
        "note_title": "Название заметки:",
        "note_text": "Вставьте текст / конспект:",
        "save_note": "➕ Сохранить заметку",
        "active_sources": "Активные источники",
        "no_sources": "Источников пока нет. Можно сразу использовать Тренер экзаменов.",
        "remove": "🗑️ Удалить",
        "chat_title": "💬 Чат по источникам (Режим NotebookLM)",
        "chat_desc": "Задавай вопросы по загруженным материалам.",
        "chat_input": "Задай вопрос по материалам...",
        "trainer_title": "🎓 Тренер экзаменов",
        "trainer_upload": "📄 Необязательно: загрузите лист экзамена (.pdf, .png, .jpg, .txt)",
        "photo_tip": "🔒 Совет: закройте своё имя на фото перед загрузкой.",
        "analyze_exam_btn": "🔍 Разобрать мой экзамен и ошибки",
        "analyze_exam_need_file": "Сначала загрузите фото или PDF экзамена!",
        "topic_label": "Тема урока:",
        "gen_q": "🎲 Создать вопрос",
        "question_label": "Задание:",
        "hint_btn": "💡 Показать подсказку",
        "sol_btn": "📖 Показать пример ответа",
        "answer_label": "Твой ответ:",
        "answer_ph": "Напиши полный ответ здесь...",
        "grade_btn": "✅ Оценить как немецкий учитель",
        "empty_answer_warn": "Сначала напишите ответ!",
        "studio_title": "✨ Студия учёбы",
        "studio_desc": "Создавай конспекты, карточки или рабочие листы в один клик.",
        "notes_btn": "📝 Конспект / Итог",
        "cards_btn": "🃏 5 Карточек / Тест",
        "ws_btn": "📄 Рабочий лист (AFB I–III)",
        "download_btn": "📥 Скачать",
        "progress_title": "📊 Твой прогресс",
        "m_tasks": "Выполнено заданий",
        "m_sources": "Загружено источников",
        "m_level": "Текущий уровень",
        "no_history": "Оценённых заданий пока нет.",
    },
    "العربية (Arabisch)": {
        "subtitle": "منصتك الذكية للدراسة في المدارس الألمانية: ارفع ملاحظاتك، افهم الدروس، وتدرب على الامتحانات (AFB I–III)",
        "settings": "⚙️ الإعدادات",
        "language": "🌍 اللغة",
        "subject": "المادة الدراسية",
        "operator": "المطلوب (المستوى)",
        "privacy_title": "🔒 الخصوصية (DSGVO)",
        "privacy_text": "• لا توجد قاعدة بيانات: كل شيء يبقى مؤقتاً في هذه الجلسة فقط.\n• لا ترفع أسماء حقيقية أو بيانات شخصية.\n• تتم معالجة الطلبات عبر Google Gemini API.",
        "delete_data": "🗑️ حذف بيانات الجلسة",
        "deleted_msg": "تم حذف بيانات الجلسة!",
        "api_warning": "الذكاء الاصطناعي غير متصل: يرجى إضافة `GEMINI_API_KEY` في Streamlit Secrets.",
        "sources_loaded": "مصادر محملة",
        "tabs": ["📚 المصادر", "💬 محادثة المصادر", "🎓 مدرب الامتحان", "✨ استوديو الدراسة", "👥 غرفة الدراسة", "💬 الدردشة", "📊 التقدم"],
        "sources_title": "📚 مصادرك الدراسية (PDF، ملاحظات)",
        "sources_desc": "ارفع ملفاتك أو الصق ملاحظاتك.",
        "upload_label": "رفع ملفات (.pdf, .txt, .md)",
        "note_title": "عنوان الملاحظة:",
        "note_text": "الصق النص / الملاحظات:",
        "save_note": "➕ حفظ الملاحظة",
        "active_sources": "المصادر النشطة",
        "no_sources": "لا توجد مصادر بعد. يمكنك استخدام مدرب الامتحان مباشرة.",
        "remove": "🗑️ إزالة",
        "chat_title": "💬 محادثة المصادر (وضع NotebookLM)",
        "chat_desc": "اسأل عن المواد التي رفعتها.",
        "chat_input": "اسأل سؤالاً عن دروسك...",
        "trainer_title": "🎓 مدرب الامتحانات",
        "trainer_upload": "📄 اختياري: ارفع ورقة الامتحان أو الكتاب (.pdf, .png, .jpg, .txt)",
        "photo_tip": "🔒 نصيحة: غطِّ اسمك في الصورة قبل الرفع.",
        "analyze_exam_btn": "🔍 تحليل امتحاني وأخطائي",
        "analyze_exam_need_file": "يرجى رفع صورة أو PDF للامتحان أولاً!",
        "topic_label": "موضوع الدرس:",
        "gen_q": "🎲 توليد سؤال تدريبي",
        "question_label": "السؤال / المهمة:",
        "hint_btn": "💡 عرض تلميح",
        "sol_btn": "📖 عرض الحل النموذجي",
        "answer_label": "إجابتك:",
        "answer_ph": "اكتب إجابتك الكاملة هنا...",
        "grade_btn": "✅ تقييم كمعلم ألماني",
        "empty_answer_warn": "يرجى كتابة إجابتك أولاً!",
        "studio_title": "✨ استوديو الدراسة",
        "studio_desc": "أنشئ ملخصات أو بطاقات تعليمية بضغطة زر.",
        "notes_btn": "📝 ملخص الدرس",
        "cards_btn": "🃏 5 بطاقات / اختبار",
        "ws_btn": "📄 ورقة عمل (AFB I–III)",
        "download_btn": "📥 تحميل النتيجة",
        "progress_title": "📊 تقدمك الدراسي",
        "m_tasks": "المهام المكتملة",
        "m_sources": "المصادر المحملة",
        "m_level": "المستوى الحالي",
        "no_history": "لا توجد مهام مقيمة بعد.",
    },
}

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
if "page" not in st.session_state:
    st.session_state["page"] = "home"
if "sources" not in st.session_state:
    st.session_state["sources"] = []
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


@st.cache_resource
def get_study_rooms():
    """Shared in-memory study rooms so friends with the same Room Code can chat together."""
    return {}


# --- HELPERS ---
def get_client(api_key: str):
    if not api_key or not api_key.strip():
        return None
    return genai.Client(api_key=api_key.strip())


def mask_personal_info(text: str) -> str:
    """Masks obvious personal info (emails, phone numbers) before sending text to the AI."""
    if not text:
        return text
    # Mask email addresses
    text = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "[E-MAIL ENTFERNT]", text)
    # Mask phone numbers (e.g. +49 170 1234567, 0170-1234567, etc.)
    text = re.sub(r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,5}\)?[\s.-]?){2,4}\d{2,4}(?!\d)", "[TELEFON ENTFERNT]", text)
    return text


def build_contents_with_sources(prompt: str, extra_file=None):
    parts = []
    if st.session_state["sources"]:
        parts.append("Nutze die folgenden hochgeladenen Lernquellen des Schülers:\n")
        for idx, src in enumerate(st.session_state["sources"], start=1):
            if src["type"] == "text":
                parts.append(f"\n--- QUELLE {idx}: {src['name']} ---\n{mask_personal_info(src['content'])}\n")
            elif src["type"] == "pdf":
                parts.append(f"\n--- QUELLE {idx} (PDF): {src['name']} ---\n")
                parts.append(types.Part.from_bytes(data=src["content"], mime_type="application/pdf"))
    if extra_file is not None:
        parts.append(f"\n--- EXTRA AUFGABENBLATT / BUCHSEITE: {extra_file.name} ---\n")
        fname = extra_file.name.lower()
        data = extra_file.getvalue()
        if fname.endswith(".pdf"):
            parts.append(types.Part.from_bytes(data=data, mime_type="application/pdf"))
        elif fname.endswith((".png", ".jpg", ".jpeg")):
            mime = "image/png" if fname.endswith(".png") else "image/jpeg"
            parts.append(types.Part.from_bytes(data=data, mime_type=mime))
        else:
            parts.append(mask_personal_info(data.decode("utf-8", errors="replace")))
    parts.append(f"\n--- AUFGABE / ANFRAGE ---\n{mask_personal_info(prompt)}")
    return parts


def generate_with_sources(client, prompt: str, use_pro: bool = False, language: str = "Deutsch", extra_file=None) -> str:
    contents = build_contents_with_sources(prompt, extra_file=extra_file)
    model_name = "gemini-3.5-flash-lite"
    system_instruction = (
        "Du bist Note1AI, ein hochpräziser KI-Tutor und Fachlehrer für deutsche Schulen. "
        "Halte dich streng an die deutschen Anforderungsbereiche (AFB I: Reproduktion, AFB II: Transfer, AFB III: Reflexion/Urteil) "
        "und die offiziellen Operatoren. "
        "Wenn Lernquellen hochgeladen wurden, stütze dich primär darauf und zitiere sie mit [Quelle X]. "
        "Wenn keine Quellen hochgeladen wurden oder die Frage darüber hinausgeht, nutze dein allgemeines Fachwissen nach deutschem Lehrplan, um dem Schüler bestmöglich zu helfen. "
        f"WICHTIG: Antworte, erkläre und bewerte IMMER in der ausgewählten Sprache: '{language}'. "
        "Wenn die Sprache nicht Deutsch ist, erkläre alles verständlich in dieser Sprache, aber nenne wichtige deutsche Fachbegriffe oder Operatoren zusätzlich in Klammern, damit der Schüler sie für die Schule lernt."
    )
    for attempt in range(3):
        try:
            res = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3 if use_pro else 0.5,
                ),
            )
            return (res.text or "").strip()
        except Exception as e:
            if ("503" in str(e) or "UNAVAILABLE" in str(e)) and attempt < 2:
                time.sleep(2)
                continue
            raise


# --- SIDEBAR ---
app_language = st.sidebar.selectbox(
    "🌍 Sprache / Language",
    [
        "Deutsch",
        "English",
        "Türkçe (Türkisch)",
        "العربية (Arabisch)",
        "Українська (Ukrainisch)",
        "Русский (Russisch)",
        "Français (Französisch)",
        "Español (Spanisch)",
        "Polski (Polnisch)",
    ],
)

t = TRANSLATIONS.get(app_language, TRANSLATIONS["English"])

st.sidebar.header(t["settings"])

secret_key = ""
try:
    secret_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    secret_key = ""

env_key = os.environ.get("GEMINI_API_KEY", "")
api_key = secret_key or env_key

subject = st.sidebar.selectbox(
    t["subject"],
    [
        "Deutsch", "Mathematik", "Englisch", "Französisch", "Spanisch", "Latein",
        "Biologie", "Chemie", "Physik", "Informatik",
        "Geschichte", "Erdkunde / Geographie", "Politik & Wirtschaft / Sozialkunde",
        "Ethik / Philosophie", "Religion", "Kunst", "Musik", "Sport (Theorie)",
    ],
)

operator = st.sidebar.selectbox(t["operator"], list(OPERATOR_INFO.keys()))

st.sidebar.divider()
st.sidebar.subheader(t["privacy_title"])
st.sidebar.caption(t["privacy_text"])
if st.sidebar.button(t["delete_data"], use_container_width=True):
    for key in ["sources", "chat_messages", "history", "generated_q", "hint_text", "sample_solution", "studio_output"]:
        st.session_state[key] = [] if key in ["sources", "chat_messages", "history"] else ""
    st.sidebar.success(t["deleted_msg"])
    st.rerun()

client = get_client(api_key)

# --- HEADER ---
st.markdown(
    f"""
    <div class="main-header">
        <h1>🎓 Note1AI</h1>
        <p>{t['subtitle']}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="badge-row">
        <span class="badge">📚 {subject}</span>
        <span class="badge">🎯 {operator}</span>
        <span class="badge">🌍 {app_language}</span>
        <span class="badge">📎 {len(st.session_state['sources'])} {t['sources_loaded']}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

if not client:
    st.warning(t["api_warning"])

# --- CLEAN NAVIGATION (HOME OR ACTIVE TOOL) ---
page = st.session_state["page"]

if page != "home":
    if st.button("← Home", key="back_home_btn"):
        st.session_state["page"] = "home"
        st.rerun()

if page == "home":
    c_top1, c_top2 = st.columns(2)
    with c_top1:
        st.markdown(
            '<div class="feature-card card-blue"><h3>💬 Ask anything</h3><p>General questions &amp; source chat</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Ask anything", key="nav_ask", use_container_width=True):
            st.session_state["page"] = "ask"
            st.rerun()

        st.markdown(
            '<div class="feature-card card-green"><h3>🎓 Klausur training</h3><p>Operators AFB I–III &amp; exam grader</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Klausur training", key="nav_klausur", use_container_width=True):
            st.session_state["page"] = "klausur"
            st.rerun()

    with c_top2:
        st.markdown(
            '<div class="feature-card card-purple"><h3>📚 My notes</h3><p>Photo, PDF or text sources</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open My notes", key="nav_notes", use_container_width=True):
            st.session_state["page"] = "notes"
            st.rerun()

        st.markdown(
            '<div class="feature-card card-pink"><h3>👥 Learn together</h3><p>Chat &amp; call friends</p></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Learn together", key="nav_together", use_container_width=True):
            st.session_state["page"] = "together"
            st.rerun()

    st.markdown(
        f"""
        <div class="streak-banner">
            <div><strong>🔥 {len(st.session_state['history'])} tasks completed</strong> • Keep practicing <em>{operator.split('(')[0].strip()}</em>!</div>
            <div>📚 {subject}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("📊 View Progress & Study Studio", key="nav_progress", use_container_width=True):
        st.session_state["page"] = "progress"
        st.rerun()

# --- PAGE: MY NOTES (SOURCES) ---
if page == "notes":
    st.subheader(t["sources_title"])
    st.caption(t["sources_desc"])

    col_u1, col_u2 = st.columns(2)
    with col_u1:
        uploaded_files = st.file_uploader(
            t["upload_label"],
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
        )
        if uploaded_files:
            existing_names = {s["name"] for s in st.session_state["sources"]}
            added = 0
            for f in uploaded_files:
                if f.name not in existing_names:
                    if f.name.lower().endswith(".pdf"):
                        st.session_state["sources"].append({"name": f.name, "type": "pdf", "content": f.read()})
                    else:
                        st.session_state["sources"].append({"name": f.name, "type": "text", "content": f.read().decode("utf-8", errors="replace")})
                    added += 1
            if added:
                st.rerun()

    with col_u2:
        note_title = st.text_input(t["note_title"])
        note_text = st.text_area(t["note_text"], height=120)
        if st.button(t["save_note"], use_container_width=True):
            if note_title.strip() and note_text.strip():
                st.session_state["sources"].append({"name": note_title.strip(), "type": "text", "content": note_text.strip()})
                st.rerun()

    st.divider()
    st.markdown(f"### {t['active_sources']}")
    if not st.session_state["sources"]:
        st.info(t["no_sources"])
    else:
        for i, src in enumerate(st.session_state["sources"]):
            c1, c2 = st.columns([5, 1])
            icon = "📄" if src["type"] == "pdf" else "📝"
            c1.write(f"{icon} **{src['name']}**")
            if c2.button(t["remove"], key=f"del_src_{i}"):
                st.session_state["sources"].pop(i)
                st.rerun()

# --- PAGE: ASK ANYTHING (CHAT) ---
if page == "ask":
    st.subheader(t["chat_title"])
    st.caption(t["chat_desc"])

    for msg in st.session_state["chat_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_q = st.chat_input(t["chat_input"])
    if user_q:
        if not client:
            st.error(t["api_warning"])
        else:
            st.session_state["chat_messages"].append({"role": "user", "content": user_q})
            with st.chat_message("user"):
                st.markdown(user_q)

            with st.chat_message("assistant"):
                with st.spinner("..."):
                    try:
                        chat_prompt = f"""
                        Du bist ein hilfreicher Lern-Assistent für das deutsche Schulfach {subject}.
                        Beantworte die folgende Schülerfrage präzise und verständlich.
                        Stütze deine Antwort primär auf hochgeladene Quellen und nenne jeweils die Quelle (z. B. [Quelle 1]).
                        Frage: {user_q}
                        """
                        answer = generate_with_sources(client, chat_prompt, language=app_language)
                        st.markdown(answer)
                        st.session_state["chat_messages"].append({"role": "assistant", "content": answer})
                    except Exception as e:
                        st.error(f"Error: {e}")

# --- PAGE: KLAUSUR TRAINING ---
if page == "klausur":
    st.subheader(t["trainer_title"])
    exam_file = st.file_uploader(
        t["trainer_upload"],
        type=["pdf", "png", "jpg", "jpeg", "txt", "md"],
        key="trainer_file_uploader",
    )
    st.caption(t["photo_tip"])
    if st.button(t["analyze_exam_btn"], use_container_width=True, disabled=not client):
        if exam_file is None:
            st.warning(t["analyze_exam_need_file"])
        else:
            with st.spinner("..."):
                try:
                    analyze_prompt = f"""
                    Ein Schüler hat eine schlechte Note in {subject} bekommen und seine geschriebene Klausur / sein Aufgabenblatt hochgeladen.
                    Analysiere das hochgeladene Dokument gründlich und einfühlsam:
                    1. **Gefundene Fehler:** Liste die konkreten Fehler (inhaltlich, sprachlich oder bei den Operatoren) klar auf.
                    2. **Warum wurden Punkte abgezogen?** Erkläre verständlich, was gefehlt hat.
                    3. **Was du beim nächsten Mal besser machen kannst:** Gib 3 konkrete, sofort umsetzbare Tipps.
                    4. **Kurzer Lernplan:** Was sollte der Schüler als Nächstes üben, um sich auf eine 1–2 zu verbessern?
                    """
                    analysis = generate_with_sources(client, analyze_prompt, use_pro=True, language=app_language, extra_file=exam_file)
                    st.markdown(analysis)
                except Exception as e:
                    st.error(f"Error: {e}")
    col_q1, col_q2 = st.columns([3, 1])
    with col_q1:
        topic = st.text_input(t["topic_label"], value="Aktuelles Thema")
    with col_q2:
        st.write("")
        st.write("")
        if st.button(t["gen_q"], use_container_width=True, disabled=not client):
            with st.spinner("..."):
                try:
                    q_prompt = f"""
                    Erstelle eine realistische Prüfungsfrage für das Fach {subject} zum Thema '{topic}'.
                    Wenn Lernquellen vorhanden sind, beziehe die Frage direkt auf diese Quellen!
                    Die Frage MUSS den Operator '{operator}' verwenden.
                    Gib NUR die Aufgabenstellung aus, ohne Lösung.
                    """
                    st.session_state["generated_q"] = generate_with_sources(client, q_prompt, language=app_language, extra_file=exam_file)
                    st.session_state["hint_text"] = ""
                    st.session_state["sample_solution"] = ""
                except Exception as e:
                    st.error(f"Error: {e}")

    default_q = st.session_state["generated_q"] or f"{topic} – {operator}"
    question = st.text_area(t["question_label"], value=default_q, height=100)

    col_help1, col_help2 = st.columns(2)
    with col_help1:
        if st.button(t["hint_btn"], use_container_width=True, disabled=not client):
            with st.spinner("..."):
                try:
                    hint_prompt = f"Gib einen kurzen Denkanstoß (2-3 Stichpunkte) ohne Lösung für: {question} (Operator: {operator})"
                    st.session_state["hint_text"] = generate_with_sources(client, hint_prompt, language=app_language, extra_file=exam_file)
                except Exception as e:
                    st.error(f"Error: {e}")

    with col_help2:
        if st.button(t["sol_btn"], use_container_width=True, disabled=not client):
            with st.spinner("..."):
                try:
                    sol_prompt = f"Erstelle eine sehr gute Musterlösung (Note 1) für {subject}: {question} (Operator: {operator})"
                    st.session_state["sample_solution"] = generate_with_sources(client, sol_prompt, use_pro=True, language=app_language, extra_file=exam_file)
                except Exception as e:
                    st.error(f"Error: {e}")

    if st.session_state["hint_text"]:
        st.info(st.session_state["hint_text"])

    if st.session_state["sample_solution"]:
        with st.expander(t["sol_btn"], expanded=True):
            st.markdown(st.session_state["sample_solution"])

    student_answer = st.text_area(t["answer_label"], height=200, placeholder=t["answer_ph"])

    if st.button(t["grade_btn"], type="primary", disabled=not client):
        if not student_answer.strip():
            st.warning(t["empty_answer_warn"])
        else:
            with st.spinner("..."):
                try:
                    eval_prompt = f"""
                    Du bist ein erfahrener, fairer aber strenger Lehrer für das Fach {subject}.
                    Aufgabenstellung: {question}
                    Geforderter Operator: {operator}
                    Schülerantwort: {student_answer}

                    Bewerte die Antwort nach einem klaren Erwartungshorizont (max. 10 Punkte):
                    1. **Punkte & Schulnote (1–6):** Vergib X / 10 Punkten und leite die deutsche Schulnote ab.
                    2. **Operatoren-Check:** Wurde der Operator '{operator}' erfüllt?
                    3. **Was war gut:** 2 konkrete Stichpunkte.
                    4. **Verbesserungstipp:** 2 konkrete Stichpunkte.
                    """
                    feedback = generate_with_sources(client, eval_prompt, use_pro=True, language=app_language, extra_file=exam_file)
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
                    st.error(f"Error: {e}")

# --- PAGE: STUDY STUDIO (SHOWN IN PROGRESS/STUDIO) ---
if page == "progress":
    st.subheader(t["studio_title"])
    st.caption(t["studio_desc"])

    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        if st.button(t["notes_btn"], use_container_width=True, disabled=not client):
            with st.spinner("..."):
                try:
                    p = f"Erstelle einen übersichtlichen Lernzettel für {subject} auf Basis der Quellen."
                    st.session_state["studio_output"] = generate_with_sources(client, p, use_pro=True, language=app_language)
                except Exception as e:
                    st.error(f"Error: {e}")

    with col_s2:
        if st.button(t["cards_btn"], use_container_width=True, disabled=not client):
            with st.spinner("..."):
                try:
                    p = f"Erstelle 5 prüfungsrelevante Karteikarten (Frage + Antwort) für {subject} auf Basis der Quellen."
                    st.session_state["studio_output"] = generate_with_sources(client, p, use_pro=True, language=app_language)
                except Exception as e:
                    st.error(f"Error: {e}")

    with col_s3:
        if st.button(t["ws_btn"], use_container_width=True, disabled=not client):
            with st.spinner("..."):
                try:
                    p = f"Erstelle ein deutsches Schul-Arbeitsblatt für {subject} auf Basis der Quellen mit 3 Aufgaben (AFB I, AFB II, AFB III) und Erwartungshorizont."
                    st.session_state["studio_output"] = generate_with_sources(client, p, use_pro=True, language=app_language)
                except Exception as e:
                    st.error(f"Error: {e}")

    if st.session_state["studio_output"]:
        st.divider()
        st.markdown(st.session_state["studio_output"])
        st.download_button(
            t["download_btn"],
            data=st.session_state["studio_output"].encode("utf-8"),
            file_name=f"Note1AI_Studio_{subject}.txt",
            mime="text/plain",
        )

# --- PAGE: LEARN TOGETHER (JITSI STUDY ROOM) ---
if page == "together":
    st.subheader("👥 Learn together")
    st.info("Use a nickname. Only share your room code with friends. The host should join first and turn on lobby/password in Jitsi.")

    if "active_jitsi_room" not in st.session_state:
        st.session_state["active_jitsi_room"] = ""

    nickname = st.text_input(
        "Nickname (required)",
        placeholder="Nickname only — no real name",
        key="together_nickname",
    ).strip()

    col_c1, col_c2 = st.columns([1, 2])
    with col_c1:
        st.write("")
        st.write("")
        if st.button("🚀 Create study room", type="primary", use_container_width=True):
            if not nickname:
                st.warning("Please enter a nickname first.")
            else:
                alphabet = string.ascii_letters + string.digits
                new_code = "".join(secrets.choice(alphabet) for _ in range(24))
                st.session_state["active_jitsi_room"] = new_code
                st.rerun()

    with col_c2:
        join_code_input = st.text_input(
            "Room code",
            placeholder="Paste a friend's room code here...",
            key="together_join_code",
        ).strip()
        if st.button("🔗 Join room", use_container_width=True):
            if not nickname:
                st.warning("Please enter a nickname first.")
            elif not join_code_input:
                st.warning("Please enter a room code to join.")
            else:
                safe_code = re.sub(r"[^A-Za-z0-9_-]", "", join_code_input)
                if not safe_code:
                    st.warning("Please enter a valid room code (letters and numbers).")
                else:
                    st.session_state["active_jitsi_room"] = safe_code
                    st.rerun()

    active_room = st.session_state["active_jitsi_room"]
    if active_room:
        st.success(f"Active room code (share with friends): `{active_room}`")
        jitsi_url = (
            f"https://meet.ffmuc.net/Note1AI-{active_room}"
            "#config.startWithAudioMuted=true"
            "&config.startWithVideoMuted=true"
            "&config.prejoinConfig.enabled=true"
        )
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("🚪 Leave / close room", use_container_width=True):
                st.session_state["active_jitsi_room"] = ""
                st.rerun()
        with col_btn2:
            st.link_button("🔗 Open call in new tab", jitsi_url, use_container_width=True)

        components.html(
            f'<iframe src="{jitsi_url}" allow="camera; microphone; fullscreen; display-capture; autoplay" style="width:100%; height:650px; border:0; border-radius:12px;"></iframe>',
            height=660,
        )

# --- PAGE: PROGRESS ---
if page == "progress":
    st.divider()
    st.subheader(t["progress_title"])
    history = st.session_state["history"]

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric(t["m_tasks"], len(history))
    col_m2.metric(t["m_sources"], len(st.session_state["sources"]))
    col_m3.metric(t["m_level"], operator.split("(")[-1].replace(")", ""))

    if not history:
        st.info(t["no_history"])
    else:
        for idx, item in enumerate(history, start=1):
            with st.expander(f"#{idx} | {item['time']} – {item['subject']} ({item['topic']})"):
                st.markdown(f"**{item['operator']}**")
                st.markdown(item["question"])
                st.divider()
                st.markdown(item["feedback"])
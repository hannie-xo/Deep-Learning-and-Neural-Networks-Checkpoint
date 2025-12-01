import nltk
import streamlit as st
import speech_recognition as sr
import difflib

try:
    nltk.download("punkt")
except Exception:
    pass


def load_chat_pairs(file_path):
    pairs = {}
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            if "\t" in line:
                user, bot = line.strip().split("\t")
                pairs[user.lower()] = bot
    return pairs


chatbot_data = load_chat_pairs("chatbot.txt")


def chatbot_response(user_input):
    user_input = user_input.lower().strip()

    # direct match
    if user_input in chatbot_data:
        return chatbot_data[user_input]

    # closest match using difflib
    possible = difflib.get_close_matches(user_input, chatbot_data.keys(), n=1, cutoff=0.6)

    if possible:
        return chatbot_data[possible[0]]

    return "I'm not sure how to respond to that."


def speech_to_text():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        st.info("🎤 Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return "Sorry, I couldn't understand that."
    except sr.RequestError:
        return "Speech recognition service unavailable."


st.title("Speech-Enabled Chatbot")

st.write("Choose how you want to chat:")

mode = st.radio("Input Type", ["Text Input", "Speech Input"])


# TEXT MODE
if mode == "Text Input":
    user_msg = st.text_input("Type your message:")

    if st.button("Send"):
        if user_msg.strip():
            reply = chatbot_response(user_msg)
            st.success(f"Chatbot: {reply}")
        else:
            st.warning("Please type something.")

# SPEECH MODE
else:
    if st.button("Record Speech"):
        text = speech_to_text()
        st.write("**You said:**", text)

        reply = chatbot_response(text)
        st.success(f"Chatbot: {reply}")



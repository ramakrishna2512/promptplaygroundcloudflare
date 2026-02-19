import streamlit as st
import requests
import time

st.set_page_config(layout="wide", page_title="AI Prompt Playground")

API_URL = "https://prompt-ai-worker.vullagantiramakrishna.workers.dev"


# ---------- SESSION ----------
if "prompt_library" not in st.session_state:
    st.session_state.prompt_library = {}

if "selected_prompt" not in st.session_state:
    st.session_state.selected_prompt = ""

if "response_text" not in st.session_state:
    st.session_state.response_text = ""


# ---------- CALL AI ----------
def ask_ai(system_prompt, user_input, model, temperature):
    try:
        response = requests.post(
            API_URL,
            json={
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input}
                ],
                "temperature": temperature,
                "model": model,
                "stream": False
            },
            timeout=120,
        )

        # ❗ show API errors
        if response.status_code != 200:
            return f"❌ API Error {response.status_code}:\n{response.text}"

        content_type = response.headers.get("content-type", "")

        # ✅ If JSON returned
        if "application/json" in content_type:
            data = response.json()

            if isinstance(data, dict):
                if "result" in data and "response" in data["result"]:
                    return data["result"]["response"]

                if "response" in data:
                    return data["response"]

            return str(data)

        # ✅ If plain text returned (most common)
        text = response.text.strip()

        if not text:
            return "⚠️ Empty response from AI."

        return text

    except requests.exceptions.Timeout:
        return "⏱ Request timed out. Try again."

    except requests.exceptions.ConnectionError:
        return "🌐 Connection failed. Check internet."

    except Exception as e:
        return f"❌ Error: {e}"


# ---------- LAYOUT ----------
col_main, col_right = st.columns([3, 1])

# ===== MAIN =====
with col_main:
    st.title("🤖 Prompt Playground")

    user_input = st.text_area(
        "User Input",
        placeholder="Ask something...",
        height=120,
    )

    if st.button("▶ Run", use_container_width=True):
        if st.session_state.selected_prompt == "":
            st.warning("Select a prompt")
        elif user_input.strip() == "":
            st.warning("Enter input")
        else:
            with st.spinner("Thinking..."):
                result = ask_ai(
                    st.session_state.selected_prompt,
                    user_input,
                    st.session_state.model,
                    st.session_state.temperature
                )

            # ✅ ensure result is string
            result = str(result)

            # streaming typing effect
            st.session_state.response_text = ""
            response_box = st.empty()

            for char in result:
                st.session_state.response_text += char
                response_box.markdown(st.session_state.response_text)
                time.sleep(0.01)

# ===== RIGHT PANEL =====
with col_right:
    st.subheader("⚙️ Settings")

    # MODEL SELECTOR
    st.session_state.model = st.selectbox(
        "Model",
        [
            "@cf/meta/llama-3-8b-instruct",
            "@cf/meta/llama-3.2-3b-instruct",
            "@cf/meta/llama-3.2-1b-instruct"
        ]
    )

    # TEMPERATURE
    st.session_state.temperature = st.slider(
        "Temperature",
        0.0, 2.0, 0.7
    )

    st.divider()
    st.subheader("📚 Prompt Library")

    if st.session_state.prompt_library:
        selected_name = st.selectbox(
            "Select Prompt",
            list(st.session_state.prompt_library.keys()),
        )
        st.session_state.selected_prompt = st.session_state.prompt_library[selected_name]
    else:
        st.info("No prompts saved")

    st.divider()
    st.subheader("➕ Add Prompt")

    name = st.text_input("Prompt Name")

    content = st.text_area(
        "Prompt Content",
        height=150,
        placeholder="System prompt...",
    )

    if st.button("💾 Save Prompt", use_container_width=True):
        if name and content:
            st.session_state.prompt_library[name] = content
            st.success("Saved!")
            st.rerun()
        else:
            st.warning("Enter name & content")

    if st.session_state.prompt_library:
        if st.button("🗑 Delete Selected"):
            del st.session_state.prompt_library[selected_name]
            st.rerun()

import streamlit as st

from config import DEFAULT_MODEL, MAX_FIELD_LENGTH, MAX_BLOG_WORD_COUNT, MIN_BLOG_WORD_COUNT
from prompts import (
    build_blog_prompt,
    build_code_explanation_prompt,
    build_email_prompt,
    build_social_post_prompt,
)
from services.gemini_service import GeminiServiceError, generate_text
from validation import InputValidationError


TASKS = (
    "Blog Writing",
    "Professional Email Drafting",
    "Code Explanation",
    "Social Media Post Generation",
)

st.set_page_config(page_title="AI Writing Assistant", page_icon="✍️", layout="wide")
st.title("AI Writing Assistant")
st.write(
    "Draft blogs and emails, explain code, or create social posts with focused AI writing tools."
)

with st.sidebar:
    st.header("Writing task")
    selected_task = st.selectbox("Choose a task", TASKS)
    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=2.0,
        value=0.7,
        step=0.1,
        help="Lower values are more consistent; higher values allow more variation.",
    )
    model = st.text_input(
        "Gemini model",
        value=DEFAULT_MODEL,
        max_chars=100,
        help="Defaults to GEMINI_MODEL from .env.",
    ).strip()
    st.caption(f"Configured model: {model or DEFAULT_MODEL}")


def _generate(task: str, prompt_builder, values: dict[str, object]) -> None:
    st.session_state.pop("generation_result", None)
    st.session_state.pop("generation_error", None)
    try:
        prompt = prompt_builder(**values)
        with st.spinner("Generating your draft…"):
            result = generate_text(prompt, model=model, temperature=temperature)
        st.session_state["generation_result"] = {
            "task": task,
            "text": result.text,
            "temperature_adjusted": result.temperature_adjusted,
            "platform": values.get("platform"),
        }
    except (InputValidationError, GeminiServiceError) as error:
        st.session_state["generation_error"] = {"task": task, "message": str(error)}
    except Exception:
        st.session_state["generation_error"] = {
            "task": task,
            "message": "Something unexpected went wrong. Please check your settings and try again.",
        }


if selected_task == "Blog Writing":
    st.subheader("Blog Writer")
    with st.form("blog_form"):
        topic = st.text_input("Blog topic", max_chars=MAX_FIELD_LENGTH)
        target_audience = st.text_input("Target audience", max_chars=MAX_FIELD_LENGTH)
        tone = st.text_input("Writing tone", value="Informative", max_chars=250)
        word_count = st.number_input(
            "Approximate word count",
            min_value=MIN_BLOG_WORD_COUNT,
            max_value=MAX_BLOG_WORD_COUNT,
            value=800,
            step=100,
        )
        submitted = st.form_submit_button("Generate blog", type="primary", use_container_width=True)
    if submitted:
        _generate(
            selected_task,
            build_blog_prompt,
            {
                "topic": topic,
                "target_audience": target_audience,
                "tone": tone,
                "approximate_word_count": int(word_count),
            },
        )

elif selected_task == "Professional Email Drafting":
    st.subheader("Professional Email Drafter")
    with st.form("email_form"):
        recipient = st.text_input("Recipient", max_chars=MAX_FIELD_LENGTH)
        purpose = st.text_input("Email purpose", max_chars=MAX_FIELD_LENGTH)
        important_details = st.text_area(
            "Important details", max_chars=MAX_FIELD_LENGTH, height=150
        )
        tone = st.selectbox("Email tone", ("Professional", "Formal", "Friendly"))
        submitted = st.form_submit_button("Draft email", type="primary", use_container_width=True)
    if submitted:
        _generate(
            selected_task,
            build_email_prompt,
            {
                "recipient": recipient,
                "purpose": purpose,
                "important_details": important_details,
                "tone": tone,
            },
        )

elif selected_task == "Code Explanation":
    st.subheader("Code Explainer")
    with st.form("code_form"):
        programming_language = st.text_input(
            "Programming language", value="Python", max_chars=100
        )
        source_code = st.text_area(
            "Source code",
            max_chars=MAX_FIELD_LENGTH,
            height=280,
            help="Your code is sent as text for explanation and is never executed by this application.",
        )
        explanation_level = st.selectbox(
            "Explanation level", ("Beginner", "Intermediate", "Advanced")
        )
        submitted = st.form_submit_button(
            "Explain code", type="primary", use_container_width=True
        )
    if submitted:
        _generate(
            selected_task,
            build_code_explanation_prompt,
            {
                "programming_language": programming_language,
                "source_code": source_code,
                "explanation_level": explanation_level,
            },
        )

else:
    st.subheader("Social Media Post Generator")
    with st.form("social_form"):
        topic = st.text_area("Topic", max_chars=MAX_FIELD_LENGTH, height=130)
        platform = st.selectbox("Platform", ("LinkedIn", "Instagram", "X"))
        tone = st.selectbox(
            "Post tone", ("Professional", "Warm", "Playful", "Informative", "Bold")
        )
        include_hashtags = st.checkbox("Include hashtags", value=True)
        submitted = st.form_submit_button(
            "Generate post", type="primary", use_container_width=True
        )
    if submitted:
        _generate(
            selected_task,
            build_social_post_prompt,
            {
                "topic": topic,
                "platform": platform,
                "tone": tone,
                "include_hashtags": include_hashtags,
            },
        )

result = st.session_state.get("generation_result")
error_state = st.session_state.get("generation_error")
if result and result["task"] == selected_task:
    st.divider()
    if result["task"] == "Social Media Post Generation":
        output_title = f"Generated {result.get('platform') or 'social media'} post"
    else:
        output_title = {
            "Blog Writing": "Generated blog",
            "Professional Email Drafting": "Draft email",
            "Code Explanation": "Code explanation",
        }[result["task"]]
    st.subheader(output_title)
    st.markdown(result["text"])
    with st.expander("Copy-friendly Markdown source"):
        st.code(result["text"], language="markdown")
    if result["temperature_adjusted"]:
        st.info(
            "Gemini requires a temperature above 0.0 for this API; 0.01 was used for this request."
        )
    if st.button("Clear output"):
        st.session_state.pop("generation_result", None)
        st.rerun()
elif error_state and error_state["task"] == selected_task:
    st.error(error_state["message"])

import os
import tempfile
import gradio as gr
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()

CHAT_MODEL = os.getenv("CHAT_MODEL", "deepseek-ai/DeepSeek-V4.1-Flash")
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "black-forest-labs/FLUX.1-dev")
VIDEO_MODEL = os.getenv("VIDEO_MODEL", "Wan-AI/Wan2.2-TI2V-5B")


def get_client() -> InferenceClient:
    token = os.getenv("HF_TOKEN", "").strip()
    if not token:
        raise gr.Error("المتغير HF_TOKEN غير مضبوط. أضفه في أسرار Codespaces أو ملف .env.")
    return InferenceClient(provider="auto", api_key=token)


def answer_question(prompt: str) -> str:
    text = (prompt or "").strip()
    if not text:
        raise gr.Error("اكتب سؤالًا أولًا.")
    try:
        client = get_client()
        completion = client.chat.completions.create(
            model=CHAT_MODEL,
            messages=[{"role": "user", "content": text}],
        )
        return completion.choices[0].message.content or "لم يرجع النموذج إجابة."
    except gr.Error:
        raise
    except Exception as exc:
        raise gr.Error(f"تعذر توليد الإجابة: {exc}") from exc


def generate_image(prompt: str, width: int, height: int):
    text = (prompt or "").strip()
    if not text:
        raise gr.Error("اكتب وصفًا للصورة أولًا.")
    try:
        client = get_client()
        return client.text_to_image(
            text,
            model=IMAGE_MODEL,
            width=int(width),
            height=int(height),
            num_inference_steps=28,
            guidance_scale=3.5,
        )
    except gr.Error:
        raise
    except Exception as exc:
        raise gr.Error(f"تعذر توليد الصورة: {exc}") from exc


def generate_video(prompt: str) -> str:
    text = (prompt or "").strip()
    if not text:
        raise gr.Error("اكتب وصفًا لمشهد الفيديو أولًا.")
    try:
        client = get_client()
        video_bytes = client.text_to_video(
            text,
            model=VIDEO_MODEL,
        )
        tmp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        tmp.write(video_bytes)
        tmp.close()
        return tmp.name
    except gr.Error:
        raise
    except Exception as exc:
        raise gr.Error(f"تعذر توليد الفيديو: {exc}") from exc


RTL_CSS = """
.gradio-container {
    direction: rtl;
    text-align: right;
}
"""

with gr.Blocks(title="مساعد الذكاء الاصطناعي الشامل", css=RTL_CSS) as demo:
    gr.Markdown("# مساعد النصوص والصور والفيديو")
    gr.Markdown("واجهة موحدة للإجابة عن الأسئلة وتوليد الصور والفيديو عبر Hugging Face Inference Providers.")

    with gr.Tab("الإجابة عن الأسئلة"):
        q_in = gr.Textbox(label="سؤالك", lines=3, placeholder="اكتب سؤالك هنا...")
        q_btn = gr.Button("إرسال", variant="primary")
        q_out = gr.Textbox(label="الإجابة", lines=8)
        q_btn.click(answer_question, inputs=q_in, outputs=q_out)

    with gr.Tab("توليد الصور"):
        img_in = gr.Textbox(label="وصف الصورة", lines=3, placeholder="صف المشهد والإضاءة والأسلوب...")
        with gr.Row():
            width_in = gr.Slider(512, 1280, value=1024, step=64, label="العرض")
            height_in = gr.Slider(512, 1280, value=768, step=64, label="الارتفاع")
        img_btn = gr.Button("توليد الصورة", variant="primary")
        img_out = gr.Image(label="النتيجة")
        img_btn.click(generate_image, inputs=[img_in, width_in, height_in], outputs=img_out)

    with gr.Tab("توليد الفيديو"):
        vid_in = gr.Textbox(label="وصف مشهد الفيديو", lines=3, placeholder="صف الحركة والمشهد والكاميرا...")
        vid_btn = gr.Button("توليد الفيديو", variant="primary")
        vid_out = gr.Video(label="الفيديو الناتج")
        vid_btn.click(generate_video, inputs=vid_in, outputs=vid_out)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)

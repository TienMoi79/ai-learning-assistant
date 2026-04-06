import os
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from google import genai

app = Flask(__name__)
CORS(app)

# Cách 1: set biến môi trường GEMINI_API_KEY trước khi chạy
# Cách 2: dán thẳng key vào đây, ví dụ: api_key="AIza...."
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_NAME = "gemini-2.5-flash-lite"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json(silent=True) or {}
        question = (data.get("question") or "").strip()
        mode = (data.get("mode") or "explain").strip().lower()

        if not question:
            return jsonify({"answer": "Bạn chưa nhập nội dung."}), 400

        if mode == "summary":
            prompt = f"""
Bạn là trợ lý học tập AI.
Hãy tóm tắt nội dung sau bằng tiếng Việt, ngắn gọn, rõ ràng, theo 6 ý chính.

Nội dung:
{question}
"""
        elif mode == "quiz":
            prompt = f"""
Bạn là trợ lý học tập AI.
Hãy tạo 6 câu hỏi ôn tập bằng tiếng Việt từ nội dung sau.
Nếu phù hợp, kèm đáp án ngắn cho từng câu.

Nội dung:
{question}
"""
        else:
            prompt = f"""
Bạn là trợ lý học tập AI.
Hãy giải thích bằng tiếng Việt, dễ hiểu, có ví dụ ngắn nếu cần.

Câu hỏi:
{question}
"""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

        answer = getattr(response, "text", None)
        if not answer:
            answer = "Không nhận được phản hồi từ Gemini."

        return jsonify({"answer": answer})

    except Exception as e:
        return jsonify({"answer": f"Lỗi: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True)
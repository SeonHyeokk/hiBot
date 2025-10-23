const input = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const chatContainer = document.getElementById("chat-container");

// 메시지 출력 함수
function addMessage(text, sender = "bot") {
  const msg = document.createElement("div");
  msg.classList.add("msg", sender);
  msg.innerHTML = text;
  chatContainer.appendChild(msg);
  chatContainer.scrollTop = chatContainer.scrollHeight;
}

// 메시지 전송
async function sendMessage() {
  const text = input.value.trim();
  if (!text) return;
  addMessage(text, "user");
  input.value = "";

  // 로딩 메시지
  const loading = document.createElement("div");
  loading.classList.add("msg", "bot");
  loading.textContent = "답변을 불러오는 중...";
  chatContainer.appendChild(loading);

  try {
    const res = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    const data = await res.json();
    loading.remove();
    addMessage(data.answer_html, "bot");
  } catch (err) {
    loading.remove();
    addMessage("⚠️ 서버 연결에 문제가 있습니다.", "bot");
  }
}

// 버튼 클릭 or 엔터키
sendBtn.addEventListener("click", sendMessage);
input.addEventListener("keypress", (e) => {
  if (e.key === "Enter") sendMessage();
});

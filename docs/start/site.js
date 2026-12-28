const controls = document.querySelector('#controls');
const copy = document.querySelector('#copy');
const statusLine = document.querySelector('#status');
const question = document.querySelector('#question');
const manual = document.querySelector('#manual');
const choices = controls.querySelectorAll('.choice');

// 三種情境，各自不同的第一問。文字要能直接貼進任何 AI。
const openers = {
  stock: '我要開一個賣自己商品的網路商店：我自己有貨，客人下單、我出貨。請先問我賣什麼、有沒有規格與庫存，再一次只問一個問題，帶我從第一步開始。',
  daigou: '我要開一個代購商店：客人挑商品、我幫他去買，再寄給客人。請先問我商品從哪來、服務費怎麼收，再一次只問一個問題，帶我從第一步開始。',
  select: '我要開一個選品轉賣的商店：我去挑貨、拍照上架，賣給客人。請先問我賣哪幾類、大概多少商品，再一次只問一個問題，帶我從第一步開始。'
};

let promptText = '';

function choose(button) {
  for (const option of choices) option.setAttribute('aria-pressed', String(option === button));
  question.textContent = openers[button.dataset.mode];
  manual.hidden = true;
  if (!copy.hidden) statusLine.textContent = '';
}

for (const button of choices) button.addEventListener('click', () => choose(button));
choose(choices[0]);
controls.hidden = false;

fetch('start/lite.txt')
  .then(response => {
    if (!response.ok) throw new Error('not ok');
    return response.text();
  })
  .then(text => {
    // 確認抓到的是說明書本體，不是 404 頁面
    if (!text.startsWith('# 獨立站開站陪練')) throw new Error('unexpected file');
    promptText = text;
    copy.textContent = '複製說明書＋我的情況';
    copy.disabled = false;
  })
  .catch(() => {
    copy.hidden = true;
    statusLine.textContent = '說明書沒載入成功，請用下方「下載純文字檔」。';
  });

copy.addEventListener('click', async () => {
  const value = promptText + '\n\n---\n\n' + question.textContent;
  try {
    await navigator.clipboard.writeText(value);
    manual.hidden = true;
    statusLine.textContent = '已複製。到你常用的 AI 新開一個對話，貼上送出，它會開始問你第一個問題。';
  } catch {
    statusLine.textContent = '瀏覽器沒允許自動複製，請長按下方文字手動複製。';
    manual.hidden = false;
    const area = manual.querySelector('textarea');
    area.value = value;
    area.focus();
    area.select();
  }
});

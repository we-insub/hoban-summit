// Tokens, webhook URLs and customer data must never be logged.
export async function sendReservationNotification(config, send = fetch) {
  const title = "호반써밋 첨단3지구 방문 상담 예약";
  const channel = config.channel;
  try {
    if (channel === "telegram") {
      if (!config.telegramToken || !config.telegramChatId) return {status:"failed",channel};
      const response = await send(`https://api.telegram.org/bot${config.telegramToken}/sendMessage`, {
        method:"POST", headers:{"Content-Type":"application/json"},
        signal:AbortSignal.timeout(5000),
        body:JSON.stringify({chat_id:config.telegramChatId,text:`${title}\n\n${config.text}`,
          protect_content:true,link_preview_options:{is_disabled:true}})
      });
      const body = await response.json();
      // HTTP 200 alone does not confirm Telegram delivery.
      return {status:response.ok && body.ok === true && Number.isInteger(body.result?.message_id)
        ? "sent" : "failed",channel};
    }
    if (channel !== "slack" || !config.webhook) return {status:"failed",channel};
    const response = await send(config.webhook, {
      method:"POST",headers:{"Content-Type":"application/json"},
      signal:AbortSignal.timeout(5000),
      body:JSON.stringify({text:"새 방문 상담 예약 · 호반써밋첨단3지구",blocks:[
        {type:"header",text:{type:"plain_text",text:title}},
        {type:"section",text:{type:"plain_text",text:config.text}}
      ]})
    });
    return {status:response.ok && (await response.text()).trim() === "ok" ? "sent" : "failed",channel};
  } catch {
    // Do not retry here: a timed-out request may already have delivered a message.
    return {status:"failed",channel};
  }
}

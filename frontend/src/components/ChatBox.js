import { useEffect, useRef } from "react";
import Message from "./Message";

function ChatBox({ messages }) {

  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages]);

  return (
    <div className="chat-box">

      {messages.map((msg, index) => (
        <Message
          key={index}
          sender={msg.sender}
          text={msg.text}
        />
      ))}

      <div ref={messagesEndRef}></div>

    </div>
  );
}

export default ChatBox;
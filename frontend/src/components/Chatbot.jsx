import React, { useState, useEffect, useRef } from 'react';
import { Coffee, MoreVertical, Send, Smile } from 'lucide-react';
import { AnimatePresence } from 'framer-motion';
import { MessageBubble } from './MessageBubble';
import { TypingIndicator } from './TypingIndicator';

export function Chatbot() {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  // Initial greeting
  useEffect(() => {
    setIsTyping(true);
    const timer1 = setTimeout(() => {
      setIsTyping(false);
      setMessages([{ id: Date.now(), text: "Halo! Selamat datang di <b>Graha Cafe</b> ☕<br>Ada yang bisa saya bantu hari ini?", isUser: false }]);
    }, 1500);
    return () => clearTimeout(timer1);
  }, []);

  const handleSend = () => {
    const text = inputText.trim();
    if (!text) return;

    // Add user message
    const userMsg = { id: Date.now(), text, isUser: true };
    setMessages(prev => [...prev, userMsg]);
    setInputText('');
    setIsTyping(true);

    // Simulate bot response
    setTimeout(() => {
      setIsTyping(false);
      const lowerText = text.toLowerCase();
      let reply = "";

      if (lowerText.includes('menu') || lowerText.includes('pesan')) {
        reply = "Kami punya Kopi Susu Graha, Caffe Latte, dan aneka Pastry. Mau pesan yang mana Kak? 🥐☕";
      } else if (lowerText.includes('jam') || lowerText.includes('buka')) {
        reply = "Graha Cafe buka setiap hari dari jam 08:00 pagi sampai 22:00 malam ya.";
      } else if (lowerText.includes('lokasi') || lowerText.includes('dimana')) {
        reply = "Lokasi kami ada di pusat kota, tepat di sebelah taman utama. Ditunggu kedatangannya!";
      } else {
        const randomReplies = [
          "Menarik! Ada lagi yang bisa Graha Bot bantu?",
          "Tentu kak, mohon ditunggu sebentar ya...",
          "Boleh, nanti bisa langsung diinfokan ke barista kami di kasir 😊",
          "Wah, itu pilihan yang pas buat menemani hari ini!"
        ];
        reply = randomReplies[Math.floor(Math.random() * randomReplies.length)];
      }

      setMessages(prev => [...prev, { id: Date.now() + 1, text: reply, isUser: false }]);
    }, 1500);
  };

  return (
    <div className="w-full h-full sm:w-[400px] sm:h-[85vh] bg-white sm:rounded-3xl shadow-2xl overflow-hidden flex flex-col relative border border-[var(--color-latte-200)]">
      
      {/* Header */}
      <div className="bg-[var(--color-latte-700)] px-5 py-4 flex items-center shadow-md z-10 rounded-b-xl backdrop-blur-sm bg-opacity-95">
        {/* Avatar */}
        <div className="w-10 h-10 bg-[var(--color-latte-100)] rounded-full flex items-center justify-center mr-3 shadow-inner">
          <Coffee className="text-[var(--color-latte-700)] w-5 h-5" />
        </div>
        {/* Info */}
        <div>
          <h1 className="text-white font-semibold text-lg leading-tight">Graha Bot</h1>
          <p className="text-[var(--color-latte-200)] text-xs flex items-center">
            <span className="w-2 h-2 bg-green-400 rounded-full inline-block mr-1"></span>
            Selalu Siap Melayani
          </p>
        </div>
        {/* Actions */}
        <button className="ml-auto text-[var(--color-latte-200)] hover:text-white transition-colors duration-200">
          <MoreVertical size={20} />
        </button>
      </div>

      {/* Chat Area */}
      <div className="flex-1 overflow-y-auto p-5 bg-[var(--color-latte-50)]">
        <div className="text-center mb-6">
          <span className="text-[10px] text-[var(--color-latte-500)] bg-[var(--color-latte-200)] bg-opacity-50 px-3 py-1.5 rounded-full font-medium">
            Hari Ini, 09:00
          </span>
        </div>
        
        <AnimatePresence>
          {messages.map((msg) => (
            <MessageBubble key={msg.id} text={msg.text} isUser={msg.isUser} />
          ))}
          {isTyping && <TypingIndicator key="typing" />}
        </AnimatePresence>
        
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="bg-white p-3 flex items-center border-t border-[var(--color-latte-200)] shadow-[0_-4px_6px_-1px_rgba(0,0,0,0.05)]">
        <button className="text-[var(--color-latte-500)] hover:text-[var(--color-latte-700)] p-2 transition-colors">
          <Smile size={24} />
        </button>
        <div className="flex-1 relative mx-2">
          <input 
            type="text" 
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
            className="w-full bg-[var(--color-latte-100)] border hover:border-[var(--color-latte-300)] focus:outline-none focus:ring-1 focus:ring-[var(--color-latte-400)] focus:border-[var(--color-latte-400)] transition-all rounded-full px-4 py-2.5 text-sm text-[var(--color-latte-800)] placeholder-[var(--color-latte-500)]" 
            placeholder="Ketik pesanan Anda..."
          />
        </div>
        <button 
          onClick={handleSend}
          disabled={!inputText.trim() || isTyping}
          className="bg-[var(--color-latte-700)] text-white rounded-full w-10 h-10 flex items-center justify-center hover:bg-[var(--color-latte-600)] transition-colors shadow-md flex-shrink-0 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Send size={18} className="translate-x-[-1px] translate-y-[1px]" />
        </button>
      </div>
    </div>
  );
}

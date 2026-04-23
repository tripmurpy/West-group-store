import React, { useState, useEffect, useRef } from 'react';
import { Coffee, MoreVertical, Send, Smile } from 'lucide-react';
import { AnimatePresence } from 'framer-motion';
import { MessageBubble } from './MessageBubble';
import { TypingIndicator } from './TypingIndicator';
import { sendMessage } from '../services/api';

export function Chatbot() {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const messagesEndRef = useRef(null);

  const [sessionId] = useState(() => crypto.randomUUID());

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const hasGreeted = useRef(false);

  // Initial greeting
  useEffect(() => {
    if (hasGreeted.current) return;
    hasGreeted.current = true;

    const showGreeting = async () => {
      setIsTyping(true);
      await new Promise(r => setTimeout(r, 1000));
      setIsTyping(false);
      setMessages([{ id: 'greet-1', text: "Halo Kak! 👋 Selamat datang di Graha Cafe!", isUser: false }]);
      
      await new Promise(r => setTimeout(r, 600));
      setIsTyping(true);
      await new Promise(r => setTimeout(r, 1500));
      setIsTyping(false);
      setMessages(prev => [...prev, { 
        id: 'greet-2', 
        text: "Kenalin, aku <b>Benny</b>, sahabat digital Kakak di sini. ☕✨", 
        isUser: false 
      }]);

      await new Promise(r => setTimeout(r, 500));
      setIsTyping(true);
      await new Promise(r => setTimeout(r, 1200));
      setIsTyping(false);
      setMessages(prev => [...prev, { 
        id: 'greet-3', 
        text: "Ada yang bisa aku bantu hari ini? Mau tanya menu favorit atau reservasi tempat?", 
        isUser: false 
      }]);
    };

    showGreeting();
  }, []);


  const handleSend = async () => {
    const text = inputText.trim();
    if (!text || isTyping) return;

    // Add user message
    const userMsg = { id: Date.now(), text, isUser: true };
    setMessages(prev => [...prev, userMsg]);
    setInputText('');
    setIsTyping(true);

    try {
      // Call real API - now returns a list of replies
      const replies = await sendMessage(text, sessionId);
      
      // Process each reply bubble with a small delay for natural feel
      for (let i = 0; i < replies.length; i++) {
        // Show typing indicator before each bubble (except maybe the first one if it's instant)
        if (i > 0) {
          setIsTyping(true);
          await new Promise(resolve => setTimeout(resolve, 800 + Math.random() * 500));
        }
        
        setIsTyping(false);
        setMessages(prev => [...prev, { 
          id: Date.now() + i + 1, 
          text: replies[i], 
          isUser: false 
        }]);
        
        // Brief pause after showing a bubble before starting the next one's "typing"
        if (i < replies.length - 1) {
          await new Promise(resolve => setTimeout(resolve, 300));
        }
      }
    } catch (error) {
      setIsTyping(false);
      setMessages(prev => [...prev, { 
        id: Date.now() + 999, 
        text: error.message, 
        isUser: false 
      }]);
    } finally {
      setIsTyping(false);
    }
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

import React from 'react';
import { motion } from 'framer-motion';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs) {
  return twMerge(clsx(inputs));
}

export function MessageBubble({ text, isUser }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ type: "spring", stiffness: 260, damping: 20 }}
      className={cn(
        "flex w-full mb-4",
        isUser ? "justify-end" : "justify-start"
      )}
    >
      <div
        className={cn(
          "max-w-[75%] px-4 py-2.5 text-sm shadow-sm",
          isUser 
            ? "bg-[var(--color-latte-500)] text-white rounded-2xl rounded-br-sm" 
            : "bg-white border border-[var(--color-latte-200)] text-[var(--color-latte-800)] rounded-2xl rounded-bl-sm"
        )}
        dangerouslySetInnerHTML={{ __html: text }}
      />
    </motion.div>
  );
}

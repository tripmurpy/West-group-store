import React from 'react';
import { motion } from 'framer-motion';

export function TypingIndicator() {
  const dotVariants = {
    initial: { y: 0 },
    animate: { y: -5 },
  };

  const dotTransition = {
    duration: 0.5,
    repeat: Infinity,
    repeatType: "reverse",
    ease: "easeInOut",
  };

  return (
    <motion.div 
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.9 }}
      className="flex w-full justify-start mb-4"
    >
      <div className="px-4 py-3 bg-white border border-[var(--color-latte-200)] rounded-2xl rounded-bl-sm shadow-sm flex space-x-1 items-center h-[38px]">
        <motion.div
          variants={dotVariants}
          transition={{ ...dotTransition, delay: 0 }}
          className="w-1.5 h-1.5 bg-[var(--color-latte-400)] rounded-full"
        />
        <motion.div
          variants={dotVariants}
          transition={{ ...dotTransition, delay: 0.15 }}
          className="w-1.5 h-1.5 bg-[var(--color-latte-400)] rounded-full"
        />
        <motion.div
          variants={dotVariants}
          transition={{ ...dotTransition, delay: 0.3 }}
          className="w-1.5 h-1.5 bg-[var(--color-latte-400)] rounded-full"
        />
      </div>
    </motion.div>
  );
}

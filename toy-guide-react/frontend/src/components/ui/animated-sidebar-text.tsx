"use client";

import * as React from "react";
import { MotionConfig, motion } from "motion/react";

import { cn } from "@/lib/utils";

interface AnimatedSidebarTextProps {
  text: string;
  active?: boolean;
  className?: string;
}

function splitText(text: string) {
  return text.split("");
}

export function AnimatedSidebarText({
  text,
  active = false,
  className,
}: AnimatedSidebarTextProps) {
  const characters = splitText(text);

  return (
    <span
      className={cn(
        "relative inline-block origin-bottom overflow-hidden",
        className,
      )}
    >
      {characters.map((char, index) => (
        <span
          key={`${char}-${index}`}
          className="relative inline-block overflow-hidden"
        >
          <MotionConfig
            transition={{
              delay: index * 0.025,
              duration: 0.3,
              ease: [0.25, 0.46, 0.45, 0.94],
            }}
          >
            <motion.span
              className="inline-block opacity-25"
              initial={{ y: "0%" }}
              animate={active ? { y: "-110%" } : { y: "0%" }}
            >
              {char === " " ? "\u00A0" : char}
            </motion.span>

            <motion.span
              className="absolute left-0 top-0 inline-block opacity-100"
              initial={{ y: "110%" }}
              animate={active ? { y: "0%" } : { y: "110%" }}
            >
              {char === " " ? "\u00A0" : char}
            </motion.span>
          </MotionConfig>
        </span>
      ))}
    </span>
  );
}

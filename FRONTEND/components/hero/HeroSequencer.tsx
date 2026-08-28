"use client";

import React, { useEffect, useRef, useState } from "react";

interface HeroSequencerProps {
  className?: string;
}

export const HeroSequencer: React.FC<HeroSequencerProps> = ({
  className = "",
}) => {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);

  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    video.play().then(() => {
      setIsPlaying(true);
    }).catch(() => {
      // Auto-play policy handled by muted + playsInline
    });
  }, []);

  return (
    <div className={`relative w-full h-full overflow-hidden ${className}`}>
      <video
        ref={videoRef}
        src="/hero_video.mp4"
        poster="/hero_poster.jpg"
        autoPlay
        loop
        muted
        playsInline
        preload="auto"
        className="w-full h-full object-cover"
        onPlaying={() => setIsPlaying(true)}
      />
    </div>
  );
};

import React from 'react';
import { Link } from 'react-router-dom';
import { FiHeart, FiDroplet, FiArrowRight } from 'react-icons/fi';

export function Hero() {
  return <section className="hero">
    <div>
      <div className="eyebrow light">A community that gives back</div>
      <h1>Every drop.<br /> <em>Every life.</em></h1>
      <p>Connect with hospitals and find blood requests where your donation can make a difference.</p>
      <Link to="/compatibility" className="button white">Explore compatibility <FiArrowRight /></Link>
    </div>
    <div className="hero-art">
      <div className="orbit one" />
      <div className="orbit two" />
      <FiDroplet />
      <span><FiHeart /> Give hope</span>
    </div>
  </section>;
}

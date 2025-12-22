import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { TrendingUp, Users, Shield, Zap, CheckCircle, ArrowRight, MessageSquare, DollarSign, BarChart3, Bell, Menu, X } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import subscriptionService from '../services/subscriptionService';
import testimonialService from '../services/testimonialService';

export default function Home() {
  const navigate = useNavigate();
  const { isAuthenticated, user } = useAuth();
  const [plans, setPlans] = useState([]);
  const [testimonials, setTestimonials] = useState([]);
  const [loading, setLoading] = useState(true);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [plansData, testimonialsData] = await Promise.all([
        subscriptionService.getPlans().catch(err => {
          console.error('Error loading plans:', err);
          return [];
        }),
        testimonialService.getTestimonials().catch(err => {
          console.error('Error loading testimonials:', err);
          return [];
        }),
      ]);
      setPlans(Array.isArray(plansData) ? plansData : []);
      setTestimonials(Array.isArray(testimonialsData) ? testimonialsData.slice(0, 3) : []);
    } catch (error) {
      console.error('Error loading data:', error);
      setPlans([]);
      setTestimonials([]);
    } finally {
      setLoading(false);
    }
  };

  const stats = [
    { value: "2,450+", label: "Active Traders" },
    { value: "87%", label: "Win Rate" },
    { value: "$2.4M+", label: "Profits Generated" },
    { value: "24/7", label: "Signal Updates" }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950 text-white">
      {/* Navigation */}
      <nav className="border-b border-slate-800 bg-slate-950/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <Link to="/" className="flex items-center gap-2">
              <TrendingUp className="w-8 h-8 text-emerald-500" />
              <span className="text-xl font-bold">CryptoSignalsPro</span>
            </Link>
            
            {/* Desktop Menu */}
            <div className="hidden md:flex gap-6">
              <a href="#features" className="hover:text-emerald-500 transition">Features</a>
              <a href="#testimonials" className="hover:text-emerald-500 transition">Testimonials</a>
              <a href="#pricing" className="hover:text-emerald-500 transition">Pricing</a>
              <Link to="/blog" className="hover:text-emerald-500 transition">Blog</Link>
            </div>

            {/* Auth Buttons */}
            <div className="hidden md:flex gap-4">
              {isAuthenticated ? (
                <>
                  <span className="text-slate-400">Welcome, {user?.first_name || 'User'}</span>
                  <button 
                    onClick={() => navigate('/dashboard')}
                    className="bg-emerald-600 hover:bg-emerald-700 px-6 py-2 rounded-lg font-medium transition"
                  >
                    Dashboard
                  </button>
                </>
              ) : (
                <>
                  <button 
                    onClick={() => navigate('/login')}
                    className="text-white hover:text-emerald-500 transition"
                  >
                    Login
                  </button>
                  <button 
                    onClick={() => navigate('/register')}
                    className="bg-emerald-600 hover:bg-emerald-700 px-6 py-2 rounded-lg font-medium transition"
                  >
                    Sign Up
                  </button>
                </>
              )}
            </div>

            {/* Mobile Menu Button */}
            <button 
              className="md:hidden"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            >
              {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>

          {/* Mobile Menu */}
          {mobileMenuOpen && (
            <div className="md:hidden py-4 space-y-4">
              <a href="#features" className="block hover:text-emerald-500">Features</a>
              <a href="#testimonials" className="block hover:text-emerald-500">Testimonials</a>
              <a href="#pricing" className="block hover:text-emerald-500">Pricing</a>
              <Link to="/blog" className="block hover:text-emerald-500">Blog</Link>
              {!isAuthenticated && (
                <>
                  <button 
                    onClick={() => navigate('/login')}
                    className="block w-full text-left"
                  >
                    Login
                  </button>
                  <button 
                    onClick={() => navigate('/register')}
                    className="block w-full bg-emerald-600 px-4 py-2 rounded-lg"
                  >
                    Sign Up
                  </button>
                </>
              )}
            </div>
          )}
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative overflow-hidden py-20 px-4">
        <div className="absolute inset-0 bg-gradient-to-r from-emerald-500/10 to-blue-500/10 blur-3xl"></div>
        <div className="max-w-7xl mx-auto relative">
          <div className="text-center max-w-4xl mx-auto">
            <div className="inline-flex items-center gap-2 bg-emerald-500/10 border border-emerald-500/20 rounded-full px-4 py-2 mb-6">
              <Zap className="w-4 h-4 text-emerald-500" />
              <span className="text-sm text-emerald-400">Join 2,450+ Profitable Traders</span>
            </div>
            <h1 className="text-5xl md:text-7xl font-bold mb-6 bg-gradient-to-r from-white via-emerald-100 to-white bg-clip-text text-transparent">
              Turn Market Signals Into Consistent Profits
            </h1>
            <p className="text-xl text-slate-300 mb-8 leading-relaxed">
              Get expertly curated crypto trading signals delivered directly to your Telegram. 
              Join our community of successful traders achieving 87% win rate.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <button 
                onClick={() => document.getElementById('pricing').scrollIntoView({ behavior: 'smooth' })}
                className="bg-emerald-600 hover:bg-emerald-700 px-8 py-4 rounded-lg font-semibold text-lg flex items-center justify-center gap-2 transition"
              >
                Start Trading Smarter
                <ArrowRight className="w-5 h-5" />
              </button>
              <button 
                onClick={() => navigate('/blog')}
                className="border border-slate-700 hover:border-emerald-500 px-8 py-4 rounded-lg font-semibold text-lg transition"
              >
                Learn More
              </button>
            </div>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mt-20">
            {stats.map((stat, idx) => (
              <div key={idx} className="text-center p-6 rounded-xl bg-slate-900/50 border border-slate-800">
                <div className="text-3xl md:text-4xl font-bold text-emerald-500 mb-2">{stat.value}</div>
                <div className="text-slate-400">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-bold mb-4">Why Traders Choose Us</h2>
            <p className="text-xl text-slate-400">Everything you need to succeed in crypto trading</p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {[
              { icon: <BarChart3 className="w-8 h-8" />, title: "Expert Analysis", desc: "Our team of professional traders analyzes markets 24/7 to deliver high-probability setups" },
              { icon: <Bell className="w-8 h-8" />, title: "Real-Time Signals", desc: "Get instant notifications on Telegram with clear entry, stop-loss, and take-profit levels" },
              { icon: <Shield className="w-8 h-8" />, title: "Risk Management", desc: "Every signal includes proper risk management to protect your capital" },
              { icon: <MessageSquare className="w-8 h-8" />, title: "Active Community", desc: "Join thousands of traders sharing insights, strategies, and success stories" },
              { icon: <Users className="w-8 h-8" />, title: "Educational Content", desc: "Learn while you earn with our comprehensive trading guides and video tutorials" },
              { icon: <DollarSign className="w-8 h-8" />, title: "USDT Payments", desc: "Simple, secure subscription payments using USDT on multiple blockchain networks" }
            ].map((feature, idx) => (
              <div key={idx} className="p-6 rounded-xl bg-slate-900/50 border border-slate-800 hover:border-emerald-500/50 transition group">
                <div className="text-emerald-500 mb-4 group-hover:scale-110 transition">{feature.icon}</div>
                <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
                <p className="text-slate-400">{feature.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Testimonials Section */}
      <section id="testimonials" className="py-20 px-4 bg-slate-900/30">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-bold mb-4">Trader Success Stories</h2>
            <p className="text-xl text-slate-400">Real results from real traders</p>
          </div>

          {loading ? (
            <div className="text-center">Loading testimonials...</div>
          ) : (
            <div className="grid md:grid-cols-3 gap-8">
              {testimonials.map((testimonial, idx) => (
                <div key={idx} className="p-6 rounded-xl bg-slate-900 border border-slate-800">
                  <div className="flex items-center gap-4 mb-4">
                    <div className="w-12 h-12 rounded-full bg-emerald-600 flex items-center justify-center font-bold">
                      {testimonial.user_name.split(' ').map(n => n[0]).join('')}
                    </div>
                    <div>
                      <div className="font-semibold">{testimonial.user_name}</div>
                      <div className="text-sm text-slate-400">{testimonial.time_period} member</div>
                    </div>
                  </div>
                  {testimonial.profit_amount && (
                    <div className="text-2xl font-bold text-emerald-500 mb-3">
                      +${parseFloat(testimonial.profit_amount).toLocaleString()}
                    </div>
                  )}
                  <p className="text-slate-300 mb-4">{testimonial.content}</p>
                  <div className="flex gap-1">
                    {[...Array(testimonial.rating)].map((_, i) => (
                      <span key={i} className="text-yellow-500">★</span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Pricing Section */}
      <section id="pricing" className="py-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-bold mb-4">Choose Your Plan</h2>
            <p className="text-xl text-slate-400">Start with any plan, upgrade anytime</p>
          </div>

          {loading ? (
            <div className="text-center">Loading plans...</div>
          ) : (
            <div className="grid md:grid-cols-3 gap-8 max-w-6xl mx-auto">
              {plans.map((plan) => (
                <div 
                  key={plan.id} 
                  className={`p-8 rounded-xl border ${plan.is_popular ? 'border-emerald-500 bg-emerald-950/20 scale-105' : 'border-slate-800 bg-slate-900/50'} relative`}
                >
                  {plan.is_popular && (
                    <div className="absolute -top-4 left-1/2 -translate-x-1/2 bg-emerald-600 px-4 py-1 rounded-full text-sm font-semibold">
                      Most Popular
                    </div>
                  )}
                  <h3 className="text-2xl font-bold mb-2">{plan.name}</h3>
                  <div className="mb-6">
                    <span className="text-4xl font-bold">{plan.price}</span>
                    <span className="text-slate-400"> USDT/{plan.duration_days}d</span>
                  </div>
                  <ul className="space-y-3 mb-8">
                    {plan.features.map((feature, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <CheckCircle className="w-5 h-5 text-emerald-500 flex-shrink-0 mt-0.5" />
                        <span className="text-slate-300">{feature}</span>
                      </li>
                    ))}
                  </ul>
                  <button 
                    onClick={() => isAuthenticated ? navigate(`/payment/${plan.id}`) : navigate('/register')}
                    className={`w-full py-3 rounded-lg font-semibold transition ${plan.is_popular ? 'bg-emerald-600 hover:bg-emerald-700' : 'bg-slate-800 hover:bg-slate-700'}`}
                  >
                    Get Started
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-800 py-12 px-4">
        <div className="max-w-7xl mx-auto text-center text-slate-400">
          <div className="flex items-center justify-center gap-2 mb-4">
            <TrendingUp className="w-6 h-6 text-emerald-500" />
            <span className="text-lg font-bold text-white">CryptoSignalsPro</span>
          </div>
          <p className="mb-4">Professional crypto trading signals delivered to your Telegram</p>
          <div className="flex justify-center gap-6 mb-6">
            <Link to="/about" className="hover:text-emerald-500 transition">About</Link>
            <Link to="/contact" className="hover:text-emerald-500 transition">Contact</Link>
            <Link to="/blog" className="hover:text-emerald-500 transition">Blog</Link>
          </div>
          <p className="text-sm">© 2024 CryptoSignalsPro. Trading involves risk. Past performance doesn't guarantee future results.</p>
        </div>
      </footer>
    </div>
  );
}
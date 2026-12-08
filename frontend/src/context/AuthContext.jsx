import React, { createContext, useContext, useState, useEffect } from 'react';
import { authLogin, authRegister } from '../services/api';

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('sentra_user');
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed?.email === 'alex.morgan@sentra.ai') {
          localStorage.removeItem('sentra_user');
          return null;
        }
        return parsed;
      }
    } catch {
      localStorage.removeItem('sentra_user');
    }
    return null;
  });

  useEffect(() => {
    if (user) {
      localStorage.setItem('sentra_user', JSON.stringify(user));
    } else {
      localStorage.removeItem('sentra_user');
    }
  }, [user]);

  const login = async (email, password = 'password123') => {
    try {
      const data = await authLogin(email, password);
      const newUser = {
        id: data.id,
        name: data.name,
        email: data.email,
        initials: data.initials,
        role: data.role || 'Security Analyst',
        token: data.token,
        loginTime: new Date().toISOString()
      };
      setUser(newUser);
      return { success: true };
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Login failed.';
      return { success: false, error: msg };
    }
  };

  const signup = async (name, email, password = 'password123') => {
    try {
      const data = await authRegister(name, email, password);
      const newUser = {
        id: data.id,
        name: data.name,
        email: data.email,
        initials: data.initials,
        role: data.role || 'Security Analyst',
        token: data.token,
        loginTime: new Date().toISOString()
      };
      setUser(newUser);
      return { success: true };
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Registration failed.';
      return { success: false, error: msg };
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('sentra_user');
  };

  return (
    <AuthContext.Provider value={{ user, isAuthenticated: !!user, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);

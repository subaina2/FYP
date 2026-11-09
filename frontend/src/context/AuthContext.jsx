import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext();

// Helper to extract a clean display name and initials from an email
const extractProfileFromEmail = (email = '', providedName = '') => {
  const cleanEmail = email.trim();
  let name = providedName.trim();

  if (!name && cleanEmail) {
    const username = cleanEmail.split('@')[0];
    name = username
      .replace(/[._-]/g, ' ')
      .replace(/\b\w/g, (char) => char.toUpperCase());
  }

  if (!name) name = 'Analyst';

  const parts = name.split(' ').filter(Boolean);
  let initials = 'AN';
  if (parts.length >= 2) {
    initials = (parts[0][0] + parts[1][0]).toUpperCase();
  } else if (parts.length === 1 && parts[0].length >= 2) {
    initials = parts[0].slice(0, 2).toUpperCase();
  } else if (cleanEmail) {
    initials = cleanEmail.slice(0, 2).toUpperCase();
  }

  return { name, initials, email: cleanEmail };
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('sentra_user');
      if (saved) {
        const parsed = JSON.parse(saved);
        // If old mock "Alex Morgan" is stored, let user login freshly with their own email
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

  const login = (email, name = '') => {
    const profile = extractProfileFromEmail(email, name);
    const newUser = {
      name: profile.name,
      email: profile.email,
      initials: profile.initials,
      role: 'Security analyst',
      loginTime: new Date().toISOString()
    };
    setUser(newUser);
    return true;
  };

  const signup = (name, email) => {
    const profile = extractProfileFromEmail(email, name);
    const newUser = {
      name: profile.name,
      email: profile.email,
      initials: profile.initials,
      role: 'Security analyst',
      loginTime: new Date().toISOString()
    };
    setUser(newUser);
    return true;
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

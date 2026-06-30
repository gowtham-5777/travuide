"use client";

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '../../context/AuthContext';

export default function LoginPage() {
  const router = useRouter();
  const { login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');

  const submit = async () => {
    setMessage('');
    try {
      await login(email, password);
      router.push('/');
    } catch (err: any) {
      setMessage(err?.message || 'Login failed');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gradient-to-br from-purple-50 to-violet-50">
      <div className="w-full max-w-4xl bg-white shadow-lg rounded-lg p-6 flex flex-col md:flex-row">
        <div className="hidden md:block md:w-1/2">
          <img src="/images/login.png" alt="Travel illustration" className="h-full w-full object-cover rounded-md" />
        </div>
        <div className="w-full md:w-1/2">
          <h1 className="text-2xl font-bold mb-4 text-center">Log in</h1>
          <input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full border p-2 mb-2 rounded"
        />
        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="w-full border p-2 mb-4 rounded"
        />
        <button onClick={submit} className="w-full bg-violet-600 text-white px-4 py-2 rounded">
          Send
        </button>
        {message && <p className="mt-4 text-center text-red-600">{message}</p>}
        </div>
      </div>
    </div>
  );
}

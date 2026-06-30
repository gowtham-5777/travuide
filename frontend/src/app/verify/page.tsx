"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { useAuth } from "../../context/AuthContext";

function VerifyContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const { verify } = useAuth();
  const [status, setStatus] = useState<"idle" | "verifying" | "success" | "error">("idle");
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    const token = searchParams.get("token");
    if (!token) {
      setMessage("Verification token is missing.");
      setStatus("error");
      return;
    }

    const doVerify = async () => {
      setStatus("verifying");
      try {
        await verify(token);
        setStatus("success");
        setMessage("Email verified successfully! Redirecting...");
        setTimeout(() => router.push("/"), 1500);
      } catch (err: unknown) {
        setStatus("error");
        setMessage(err instanceof Error ? err.message : "Verification failed");
      }
    };

    doVerify();
  }, [searchParams, router, verify]);

  return (
    <div className="w-full max-w-lg bg-white shadow-lg rounded-lg p-6">
      <h1 className="text-2xl font-bold mb-4 text-center">Verify Email</h1>
      {status === "verifying" && <p className="text-center">Verifying your email...</p>}
      {message && (
        <p className={`text-center ${status === "error" ? "text-red-600" : "text-green-600"}`}>
          {message}
        </p>
      )}
    </div>
  );
}

export default function VerifyPage() {
  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gradient-to-br from-purple-50 to-violet-50">
      <Suspense fallback={<p className="text-center">Loading...</p>}>
        <VerifyContent />
      </Suspense>
    </div>
  );
}

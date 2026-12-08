"use client";

import { useState } from "react";

import Sidebar from "@/components/layout/Sidebar";
import Dashboard from "@/components/layout/Dashboard";
import ChatPage from "@/components/ChatPage";

export default function Home() {
  const [activePage, setActivePage] = useState("dashboard");

  return (
    <div className="flex h-screen">

      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
      />

      <main className="flex-1 overflow-y-auto">

        {activePage === "dashboard" && <Dashboard onNewChat={() => setActivePage("chat")} />}

        {activePage === "chat" && <ChatPage />}

      </main>

    </div>
  );
}
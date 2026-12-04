import { createContext, useContext, useEffect, useState } from "react";
import { io } from "socket.io-client";

import { useAuth } from "./AuthContext";

const SocketContext = createContext(null);

export function SocketProvider({ children }) {
  const { user, loading } = useAuth();
  const [socket, setSocket] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem("access_token");
    if (loading || !user || !token) {
      setSocket(null);
      return undefined;
    }

    const apiUrl = (import.meta.env.VITE_API_URL || "").trim().replace(/\/+$/, "");
    const connection = io(apiUrl, {
      autoConnect: false,
      auth: { token },
      transports: ["websocket", "polling"],
      tryAllTransports: true,
      reconnection: true,
      reconnectionAttempts: Infinity,
      reconnectionDelay: 1000,
      reconnectionDelayMax: 5000,
    });
    connection.connect();
    setSocket(connection);

    return () => {
      connection.disconnect();
      setSocket(null);
    };
  }, [loading, user]);

  return <SocketContext.Provider value={socket}>{children}</SocketContext.Provider>;
}

export function useSocket() {
  return useContext(SocketContext);
}

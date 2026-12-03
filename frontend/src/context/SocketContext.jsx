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

    const connection = io(import.meta.env.VITE_API_URL || "http://localhost:5000", {
      autoConnect: false,
      auth: { token },
      transports: ["websocket", "polling"],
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

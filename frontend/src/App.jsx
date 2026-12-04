import { Navigate, Route, Routes } from "react-router-dom";

import AppShell from "./components/AppShell";
import PrivateRoute from "./components/PrivateRoute";
import CheckinReviewFormPage from "./pages/CheckinReviewFormPage";
import ChatListPage from "./pages/ChatListPage";
import ChatPage from "./pages/ChatPage";
import EstablishmentPage from "./pages/EstablishmentPage";
import FeedPage from "./pages/FeedPage";
import LoginPage from "./pages/LoginPage";
import PostFormPage from "./pages/PostFormPage";
import ProfilePage from "./pages/ProfilePage";
import RegisterPage from "./pages/RegisterPage";
import SearchPage from "./pages/SearchPage";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route element={<PrivateRoute />}>
        <Route element={<AppShell />}>
          <Route path="/" element={<Navigate to="/feed" replace />} />
          <Route path="/feed" element={<FeedPage />} />
          <Route path="/profile" element={<ProfilePage />} />
          <Route path="/chats" element={<ChatListPage />} />
          <Route path="/chats/:id" element={<ChatPage />} />
          <Route path="/search" element={<SearchPage />} />
          <Route path="/users/:id" element={<ProfilePage />} />
          <Route path="/establishments/:id" element={<EstablishmentPage />} />
          <Route path="/establishments/:id/review" element={<CheckinReviewFormPage />} />
          <Route path="/establishments/:id/checkin" element={<CheckinReviewFormPage />} />
          <Route path="/posts/new" element={<PostFormPage />} />
          <Route path="/posts/:id/edit" element={<PostFormPage />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/feed" replace />} />
    </Routes>
  );
}

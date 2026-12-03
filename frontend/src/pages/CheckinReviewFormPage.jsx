import { useEffect, useState } from "react";
import { Link, Navigate, useNavigate, useParams } from "react-router-dom";

import StarRating from "../components/StarRating";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import { getPostImageError } from "../services/media";

const maxPhotoSize = 5 * 1024 * 1024;
const allowedPhotoTypes = new Set(["image/jpeg", "image/png", "image/webp"]);

export default function CheckinReviewFormPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const isReview = window.location.pathname.endsWith("/review");
  const [rating, setRating] = useState(0);
  const [comment, setComment] = useState("");
  const [photo, setPhoto] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!photo) {
      setPreviewUrl("");
      return undefined;
    }
    const url = URL.createObjectURL(photo);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [photo]);

  if (isReview && user?.role !== "USER") {
    return <Navigate to={`/establishments/${id}`} replace />;
  }
  if (!isReview && user?.role === "MERCHANT" && user.establishment_id === id) {
    return <Navigate to={`/establishments/${id}`} replace />;
  }

  const choosePhoto = (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    setError("");
    const validationError = getPostImageError(file);
    if (validationError || !allowedPhotoTypes.has(file.type) || file.size > maxPhotoSize) {
      setPhoto(null);
      setError(validationError || "Selecione uma foto JPG, PNG ou WEBP de até 5 MB.");
      event.target.value = "";
      return;
    }
    setPhoto(file);
  };

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    if (!photo) {
      setError("A foto no estabelecimento é obrigatória.");
      return;
    }
    if (isReview && !rating) {
      setError("Escolha uma nota de 1 a 5 estrelas.");
      return;
    }
    if (!comment.trim()) {
      setError(isReview ? "O comentário da avaliação é obrigatório." : "A legenda do check-in é obrigatória.");
      return;
    }

    const formData = new FormData();
    formData.append("photo", photo);
    formData.append("comment", comment);
    if (rating) formData.append("rating", String(rating));

    setSubmitting(true);
    try {
      const endpoint = isReview ? "reviews" : "checkins";
      await api.post(`/api/establishments/${id}/${endpoint}`, formData);
      navigate(`/establishments/${id}?tab=reviews`, {
        state: { notice: isReview ? "Avaliação publicada." : "Check-in publicado." },
      });
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Não foi possível publicar o registro.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="mx-auto max-w-xl rounded-2xl bg-white p-5 shadow-sm sm:p-6">
      <Link to={`/establishments/${id}`} className="text-sm font-bold text-teal-700">← Voltar ao estabelecimento</Link>
      <h1 className="mt-3 text-2xl font-bold text-slate-900">{isReview ? "Avaliar com foto" : "Fazer check-in"}</h1>
      <p className="mt-2 text-sm text-slate-600">
        {isReview
          ? "Compartilhe sua experiência. A avaliação precisa de uma nota, comentário e foto."
          : "Registre sua visita com uma foto e uma legenda. A foto deve ser feita no estabelecimento."}
      </p>
      {error && <p role="alert" className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}

      <form onSubmit={submit} className="mt-5 space-y-5">
        {(!isReview && user?.role === "USER") && (
          <div>
            <p className="mb-2 text-sm font-semibold text-slate-700">Nota opcional</p>
            <StarRating rating={rating} onChange={setRating} />
            {rating > 0 && <button type="button" onClick={() => setRating(0)} className="mt-2 text-sm font-semibold text-teal-700">Remover nota</button>}
          </div>
        )}
        {isReview && (
          <div>
            <p className="mb-2 text-sm font-semibold text-slate-700">Sua nota <span className="text-red-600">*</span></p>
            <StarRating rating={rating} onChange={setRating} />
          </div>
        )}

        <label className="block text-sm font-semibold text-slate-700">
          Foto tirada no estabelecimento <span className="text-red-600">*</span>
          <input type="file" accept="image/*" capture="environment" onChange={choosePhoto} className="mt-2 block w-full text-sm file:mr-3 file:rounded-lg file:border-0 file:bg-teal-50 file:px-3 file:py-2 file:font-bold file:text-teal-800" />
          <span className="mt-1 block text-xs font-normal text-slate-500">JPG, PNG ou WEBP · até 5 MB</span>
        </label>
        {previewUrl && <img src={previewUrl} alt="Prévia da foto selecionada" className="aspect-square w-full rounded-xl object-cover" />}

        <label className="block text-sm font-semibold text-slate-700">
          {isReview ? "Comentário" : "Legenda do check-in"} <span className="text-red-600">*</span>
          <textarea value={comment} onChange={(event) => setComment(event.target.value)} required maxLength={5000} rows="4" className="mt-2 w-full rounded-xl border border-slate-300 px-3 py-3" placeholder={isReview ? "Como foi sua experiência?" : "Conte um pouco sobre sua visita..."} />
        </label>
        <button disabled={submitting} className="w-full rounded-xl bg-teal-700 px-4 py-3 font-bold text-white disabled:opacity-60">
          {submitting ? "Publicando..." : isReview ? "Publicar avaliação" : "Publicar check-in"}
        </button>
      </form>
    </section>
  );
}

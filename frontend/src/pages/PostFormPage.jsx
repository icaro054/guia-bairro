import { useEffect, useState } from "react";
import Cropper from "react-easy-crop";
import { Link, Navigate, useNavigate, useParams } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import { getPostImageError, maxPostImageSize } from "../services/media";

function cropImage(imageUrl, area) {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => {
      const canvas = document.createElement("canvas");
      canvas.width = area.width;
      canvas.height = area.height;
      const context = canvas.getContext("2d");
      if (!context) {
        reject(new Error("Não foi possível recortar a imagem."));
        return;
      }
      context.drawImage(image, area.x, area.y, area.width, area.height, 0, 0, area.width, area.height);
      canvas.toBlob((blob) => {
        if (!blob) {
          reject(new Error("Não foi possível gerar a imagem recortada."));
          return;
        }
        resolve(new File([blob], "post.jpg", { type: "image/jpeg" }));
      }, "image/jpeg", 0.92);
    };
    image.onerror = () => reject(new Error("Não foi possível abrir a imagem selecionada."));
    image.src = imageUrl;
  });
}

export default function PostFormPage() {
  const { id } = useParams();
  const editing = Boolean(id);
  const { user } = useAuth();
  const navigate = useNavigate();
  const [caption, setCaption] = useState("");
  const [existingImage, setExistingImage] = useState("");
  const [imageFile, setImageFile] = useState(null);
  const [imageUrl, setImageUrl] = useState("");
  const [crop, setCrop] = useState({ x: 0, y: 0 });
  const [zoom, setZoom] = useState(1);
  const [croppedArea, setCroppedArea] = useState(null);
  const [loading, setLoading] = useState(editing);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!imageFile) {
      setImageUrl("");
      setCroppedArea(null);
      return undefined;
    }
    const url = URL.createObjectURL(imageFile);
    setImageUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [imageFile]);

  useEffect(() => {
    if (!editing) return;
    api.get(`/api/posts/${id}`)
      .then(({ data }) => {
        const post = data.post;
        if (post.establishment.id !== user?.establishment_id) throw new Error("Você não pode editar esta postagem.");
        setCaption(post.caption || "");
        setExistingImage(post.image_url);
      })
      .catch((requestError) => setError(requestError.response?.data?.message || requestError.message || "Não foi possível carregar a postagem."))
      .finally(() => setLoading(false));
  }, [editing, id, user?.establishment_id]);

  if (user?.role !== "MERCHANT") return <Navigate to="/feed" replace />;

  const chooseImage = (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    setError("");
    const validationError = getPostImageError(file);
    if (validationError) {
      setImageFile(null);
      setError(validationError);
      event.target.value = "";
      return;
    }
    setCrop({ x: 0, y: 0 });
    setZoom(1);
    setCroppedArea(null);
    setImageFile(file);
  };

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    if (!editing && !imageFile) {
      setError("Selecione uma imagem para a postagem.");
      return;
    }
    setSaving(true);
    try {
      const formData = new FormData();
      formData.append("caption", caption);
      if (imageFile) {
        if (!croppedArea) throw new Error("Aguarde o carregamento da imagem antes de salvar.");
        formData.append("image", await cropImage(imageUrl, croppedArea));
      }
      if (editing) await api.put(`/api/posts/${id}`, formData);
      else await api.post("/api/posts", formData);
      navigate("/feed");
    } catch (requestError) {
      setError(requestError.response?.data?.message || requestError.message || "Não foi possível salvar a postagem.");
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <p className="rounded-2xl bg-white p-6 text-center text-slate-600">Carregando postagem...</p>;

  return (
    <section className="mx-auto max-w-xl rounded-2xl bg-white p-5 shadow-sm sm:p-6">
      <Link to="/feed" className="text-sm font-bold text-teal-700">← Voltar ao feed</Link>
      <h1 className="mt-3 text-2xl font-bold text-slate-900">{editing ? "Editar postagem" : "Nova postagem"}</h1>
      {error && <p role="alert" className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      <form onSubmit={submit} className="mt-5 space-y-5">
        <label className="block text-sm font-semibold text-slate-700">
          Imagem {editing && "(opcional para manter a atual)"}
          <input type="file" accept="image/jpeg,image/png,image/webp" capture="environment" onChange={chooseImage} className="mt-2 block w-full text-sm file:mr-3 file:rounded-lg file:border-0 file:bg-teal-50 file:px-3 file:py-2 file:font-bold file:text-teal-800" />
          <span className="mt-1 block text-xs font-normal text-slate-500">JPG, PNG ou WEBP · até {maxPostImageSize / (1024 * 1024)} MB</span>
        </label>

        {imageUrl ? (
          <div className="space-y-3">
            <div className="relative h-80 overflow-hidden rounded-xl bg-slate-900">
              <Cropper image={imageUrl} crop={crop} zoom={zoom} aspect={1} onCropChange={setCrop} onZoomChange={setZoom} onCropComplete={(_, area) => setCroppedArea(area)} />
            </div>
            <label className="block text-sm font-semibold text-slate-700">
              Zoom
              <input type="range" min="1" max="3" step="0.1" value={zoom} onChange={(event) => setZoom(Number(event.target.value))} className="mt-2 w-full accent-teal-700" />
            </label>
          </div>
        ) : existingImage ? (
          <img src={existingImage} alt="Imagem atual da postagem" className="aspect-square w-full rounded-xl object-cover" />
        ) : null}

        <label className="block text-sm font-semibold text-slate-700">
          Legenda
          <textarea value={caption} onChange={(event) => setCaption(event.target.value)} maxLength={5000} rows="4" className="mt-2 w-full rounded-xl border border-slate-300 px-3 py-3" placeholder="Conte uma novidade da sua loja..." />
        </label>
        <button disabled={saving} className="w-full rounded-xl bg-teal-700 px-4 py-3 font-bold text-white disabled:opacity-60">
          {saving ? "Salvando..." : editing ? "Salvar alterações" : "Publicar"}
        </button>
      </form>
    </section>
  );
}

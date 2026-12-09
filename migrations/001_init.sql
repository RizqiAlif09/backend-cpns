CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE IF NOT EXISTS instansi (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), slug text UNIQUE NOT NULL, nama text NOT NULL,
  jenis text, situs_resmi text, portal_seleksi text, status_dokumen text NOT NULL DEFAULT 'tersedia', diperbarui_pada timestamptz
);
CREATE TABLE IF NOT EXISTS dokumen (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), instansi_id uuid REFERENCES instansi(id), judul text NOT NULL,
  jenis text, nomor_dokumen text, tanggal_dokumen date, versi text, revisi integer DEFAULT 1, aktif boolean DEFAULT true,
  url_sumber text, sha256 text UNIQUE NOT NULL, path_berkas text NOT NULL, jumlah_halaman integer,
  status_ingest text DEFAULT 'menunggu', tanggal_unduh date
);
CREATE TABLE IF NOT EXISTS halaman (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), dokumen_id uuid NOT NULL REFERENCES dokumen(id) ON DELETE CASCADE,
  nomor integer NOT NULL, teks text, ocr boolean DEFAULT false, tabel jsonb DEFAULT '[]'::jsonb, UNIQUE(dokumen_id, nomor)
);
CREATE TABLE IF NOT EXISTS potongan (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(), chunk_id text UNIQUE NOT NULL, dokumen_id uuid NOT NULL REFERENCES dokumen(id) ON DELETE CASCADE,
  halaman_id uuid REFERENCES halaman(id) ON DELETE CASCADE, urutan integer NOT NULL, isi text NOT NULL, jumlah_token integer,
  topik text[] DEFAULT '{}', embedding vector(1024), tsv tsvector GENERATED ALWAYS AS (to_tsvector('simple', isi)) STORED,
  needs_review boolean DEFAULT false
);
CREATE INDEX IF NOT EXISTS potongan_embedding_hnsw ON potongan USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS potongan_tsv_gin ON potongan USING gin (tsv);
CREATE INDEX IF NOT EXISTS potongan_dokumen_urutan ON potongan(dokumen_id, urutan);

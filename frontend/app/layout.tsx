import type { Metadata } from "next";

import { Sidebar } from "@/app/components/Sidebar";

import "./globals.css";

export const metadata: Metadata = {
  title: "Suite Visual Profesional",
  description: "Generación de imágenes con dirección de arte (prototipo)",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="es">
      <body>
        <div className="app">
          <Sidebar />
          <main className="work">{children}</main>
        </div>
      </body>
    </html>
  );
}

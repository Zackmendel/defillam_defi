import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  weight: ["300", "400", "500", "600", "700"],
});

export const metadata: Metadata = {
  title: "DeFi Analytics Dashboard | Real-time DeFi Insights",
  description: "Comprehensive analytics dashboard for the decentralized finance ecosystem. Track TVL, adoption trends, market distribution, and historical evolution of DeFi protocols and chains.",
  keywords: ["DeFi", "analytics", "TVL", "decentralized finance", "blockchain", "protocols", "dashboard"],
  authors: [{ name: "DeFi Analytics Team" }],
  creator: "DeFi Analytics",
  publisher: "DeFi Analytics",
  robots: "index, follow",
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "https://defi-analytics.com",
    title: "DeFi Analytics Dashboard",
    description: "Real-time insights into the decentralized finance ecosystem",
    siteName: "DeFi Analytics",
  },
  twitter: {
    card: "summary_large_image",
    title: "DeFi Analytics Dashboard",
    description: "Real-time insights into the decentralized finance ecosystem",
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
    { media: "(prefers-color-scheme: dark)", color: "#0a0a0a" },
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={inter.variable}>
      <body className={`${inter.className} antialiased`}>
        {children}
      </body>
    </html>
  );
}

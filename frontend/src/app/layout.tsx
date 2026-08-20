import "./globals.css";

export const metadata = { title: "AttendAI Admin", description: "Face recognition attendance administration" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}

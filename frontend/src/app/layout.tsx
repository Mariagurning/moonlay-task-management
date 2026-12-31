import Theme from "./Theme";
import "./globals.css";

export const metadata = {
  title: "Taskora | Task Management",
  description: "Organize your tasks effortlessly",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body><Theme/>{children}</body>
    </html>
  );
}

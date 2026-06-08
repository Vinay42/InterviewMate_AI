import AuthForm from "@/components/AuthForm";

export default function RegisterPage() {
  return (
    <div className="flex justify-center py-10">
      <AuthForm mode="register" />
    </div>
  );
}

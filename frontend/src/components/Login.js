import { useState } from "react";

function Login({ setShowLogin, setShowSignup }) {

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleLogin = async () => {

    try {

      const response = await fetch("http://127.0.0.1:5000/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          email,
          password
        })
      });

      const data = await response.json();

      // SUCCESS
      if (response.status === 200) {

        alert("Login successful");

        // Hide login page
        setShowLogin(false);

        // Make sure signup page is also hidden
        setShowSignup(false);

      }

      // FAILED LOGIN
      else {

        alert(data.message);

      }

    } catch (error) {

      console.error(error);

      alert("Login failed");
    }
  };

  return (
    <div className="auth-container">

      <div className="auth-box">

        <h2>Login</h2>

        <input
          type="email"
          placeholder="Enter Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <input
          type="password"
          placeholder="Enter Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button onClick={handleLogin}>
          Login
        </button>

        <p>
          Don't have an account?{" "}
          <span onClick={() => {
            setShowLogin(false);
            setShowSignup(true);
          }}>
            Signup
          </span>
        </p>

      </div>

    </div>
  );
}

export default Login;
import { useState } from "react";

function Signup({ setShowLogin, setShowSignup }) {

  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleSignup = async () => {

    try {

      const response = await fetch("http://127.0.0.1:5000/signup", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          username,
          email,
          password
        })
      });

      const data = await response.json();

      alert(data.message);

      if (response.status === 201) {
        setShowSignup(false);
        setShowLogin(true);
      }

    } catch (error) {
      console.error(error);
      alert("Signup failed");
    }
  };

  return (
    <div className="auth-container">

      <div className="auth-box">

        <h2>Signup</h2>

        <input
          type="text"
          placeholder="Enter Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />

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

        <button onClick={handleSignup}>
          Signup
        </button>

        <p>
          Already have an account?{" "}
          <span onClick={() => {
            setShowSignup(false);
            setShowLogin(true);
          }}>
            Login
          </span>
        </p>

      </div>

    </div>
  );
}

export default Signup;
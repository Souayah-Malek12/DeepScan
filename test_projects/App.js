// App.js - A small React component with a hooks dependency issue.

import React, { useState, useEffect } from 'react';

function App() {
  const [count, setCount] = useState(0);
  let message = "Counting up"; // Unused variable warning if ESLint checks this

  // ISSUE: 'count' is used in the useEffect body but is missing from the dependency array.
  // This will trigger an ESLint warning if you have eslint-plugin-react-hooks configured.
  useEffect(() => {
    // This function will run when the component mounts.
    const timer = setInterval(() => {
      setCount(prevCount => prevCount + 1);
    }, 1000);

    return () => clearInterval(timer);
  }, []); // <-- Missing dependency: ESLint violation

  return (
    <div>
      <h1>React Agent Test</h1>
      <p>Count: {count}</p>
      <button onClick={() => setCount(0)}>Reset</button>
    </div>
  );
}

export default App;
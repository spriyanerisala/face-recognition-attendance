import { useState } from "react";

const BASE_URL = import.meta.env.VITE_BACKEND_URL

export default function App() {
  const [running, setRunning] = useState(false);
  const [attendance, setAttendance] = useState([]);

  const startSystem = async () => {
    try {
      setRunning(true);

      const res = await fetch(`${BASE_URL}/start`, {
        method: "POST",
      });

      const data = await res.json();
      console.log(data);
    } catch (error) {
      console.error("Start error:", error);
    }
  };

  // stop backend camera
  const stopSystem = async () => {
    try {
      setRunning(false);

      const res = await fetch(`${BASE_URL}/stop`, {
        method: "POST",
      });

      const data = await res.json();
      console.log(data);
    } catch (error) {
      console.error("Stop error:", error);
    }
  };

  // fetch attendance data
  const loadAttendance = async () => {
    try {
      const res = await fetch(`${BASE_URL}/attendance`);
      const data = await res.json();
      setAttendance(data);
    } catch (error) {
      console.error("Attendance error:", error);
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white flex flex-col items-center p-6">

      <h1 className="text-3xl font-bold text-blue-400 mb-6">
        Face Recognition Attendance System
      </h1>

      {/* Buttons */}
      <div className="flex gap-4 mb-6">
        <button
          onClick={startSystem}
          className="bg-green-500 px-6 py-2 rounded-xl hover:bg-green-600"
        >
          Start Camera
        </button>

        <button
          onClick={stopSystem}
          className="bg-red-500 px-6 py-2 rounded-xl hover:bg-red-600"
        >
          Stop Camera
        </button>

        <button
          onClick={loadAttendance}
          className="bg-blue-500 px-6 py-2 rounded-xl hover:bg-blue-600"
        >
          Load Attendance
        </button>
      </div>

      {/* Status */}
      <div className="mb-6">
        Status:{" "}
        <span className={running ? "text-green-400" : "text-red-400"}>
          {running ? "Running" : "Stopped"}
        </span>
      </div>

      {/* Attendance Table */}
      <div className="w-full max-w-md bg-gray-800 rounded-xl p-4">
        <h2 className="text-xl mb-4">Attendance List</h2>

        <table className="w-full text-left">
          <thead>
            <tr className="text-gray-400">
              <th>Name</th>
              <th>Time</th>
            </tr>
          </thead>

          <tbody>
            {attendance.map((item, index) => (
              <tr key={index} className="border-t border-gray-700">
                <td>{item.Name}</td>
                <td>{item.Time}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
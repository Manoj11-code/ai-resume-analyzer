document.getElementById("analyzeBtn").onclick = async function () {

    const resumeFile = document.getElementById("resume").files[0];
    const jobDesc = document.getElementById("jobdesc").value;

    const formData = new FormData();
    formData.append("resume", resumeFile);
    formData.append("job_description", jobDesc);

    const response = await fetch("http://127.0.0.1:8000/analyze", {
        method: "POST",
        body: formData
    });

    const data = await response.json();

    document.getElementById("result").innerHTML =
        "Match Score: " + data.match_score + "%<br><br>" +
        "Matched Skills: " + data.matched_skills.join(", ") + "<br><br>" +
        "Missing Skills: " + data.missing_skills.join(", ");
};
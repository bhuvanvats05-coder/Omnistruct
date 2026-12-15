/**
 * IRIS NITK - Automated Gyan Placement Review Scraper
 * 
 * Instructions:
 * 1. Open Google Chrome on https://iris.nitk.ac.in/gyan/categories/8
 * 2. Press F12 (or Right-Click -> Inspect) and switch to the 'Console' tab.
 * 3. Copy and paste this ENTIRE script into the Console and press Enter.
 * 
 * What it does:
 * - Scrapes the review links from the current page (or filtered department)
 * - Automatically fetches each senior's full interview experience (selection process, rounds, questions, advice)
 * - Downloads a single clean file: "iris_reviews_full.json"
 */

(async function scrapeIrisGyan() {
  console.log("🚀 Starting IRIS NITK Gyan Placement Review Scraper...");

  // 1. Find all review links on the current page
  const rows = document.querySelectorAll("table tbody tr");
  const reviewTasks = [];

  rows.forEach((tr, index) => {
    const cols = Array.from(tr.querySelectorAll("td")).map(td => td.innerText.trim());
    const linkEl = tr.querySelector("a[href*='/gyan/reviews/']");
    if (linkEl && cols.length >= 6) {
      reviewTasks.push({
        student_name: cols[0],
        category: cols[1],
        company: cols[2],
        grad_year: cols[3],
        branch: cols[4],
        degree: cols[5],
        review_url: linkEl.href,
        review_id: linkEl.href.split("/").pop()
      });
    }
  });

  console.log(`📋 Found ${reviewTasks.length} reviews on this page. Fetching detailed interview reports...`);

  const fullResults = [];

  for (let i = 0; i < reviewTasks.length; i++) {
    const task = reviewTasks[i];
    console.log(`[${i + 1}/${reviewTasks.length}] Fetching review for: ${task.student_name} (${task.company})...`);
    
    try {
      const resp = await fetch(task.review_url);
      const htmlText = await resp.text();
      const parser = new DOMParser();
      const doc = parser.parseFromString(htmlText, "text/html");

      // Extract all Q&A / Review Sections from the page
      const contentSections = [];
      const headings = doc.querySelectorAll("h1, h2, h3, h4, h5, strong, .card-title, label");
      
      doc.querySelectorAll(".card, .panel, .form-group, .row, article, section").forEach(card => {
        const text = card.innerText.trim();
        if (text.length > 30 && !contentSections.some(s => s.includes(text.substring(0, 50)))) {
          contentSections.push(text);
        }
      });

      // Extract raw body text
      const mainBody = doc.querySelector("main") || doc.querySelector(".content") || doc.body;
      const fullText = mainBody ? mainBody.innerText : "";

      fullResults.push({
        ...task,
        full_experience_text: fullText,
        extracted_sections: contentSections
      });

      // Gentle pause to avoid flooding
      await new Promise(r => setTimeout(r, 600));
    } catch (err) {
      console.error(`Failed to fetch ${task.review_url}:`, err);
    }
  }

  console.log(`✅ Finished extracting ${fullResults.length} detailed reviews!`);

  // Trigger JSON download
  const blob = new Blob([JSON.stringify(fullResults, null, 2)], { type: "application/json" });
  const downloadUrl = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = downloadUrl;
  a.download = "iris_reviews_full.json";
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(downloadUrl);

  console.log("🎉 iris_reviews_full.json downloaded to your Downloads folder! Move it into 'data extraction/' to merge.");
})();


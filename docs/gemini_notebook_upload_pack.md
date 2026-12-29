# Gemini Notebook (NotebookLM) Upload Pack — Retail Executive Scorecard Power BI Suite

## Safe Files to Upload
- [ ] `README.md`
- [ ] `docs/data_model_and_ux.md`
- [ ] `docs/Retail_Executive_Scorecard_Dashboard.pdf`
- [ ] `dax/retail_scorecard_measures.dax`

## Do NOT Upload
- Classroom Excel practice workbooks containing student or sample employee names
- Raw `BADV Group1 Dashboard.pbix` (10.4 MB binary with Power BI Service `Connections` GUIDs)

## 4 Grounding Prompts for Gemini Notebook
1. **Dynamic Metric Switcher Q&A:** *"Explain how the disconnected `Metric Selection` table and `SWITCH(SELECTEDVALUE(...))` pattern work on Page 2, and compare this approach against Power BI Field Parameters."*
2. **Bookmark Design Trade-Offs:** *"Walk through the `Monthly view` ↔ `Quarterly View` bookmark toggle on Page 2 (45 visuals) and suggest how to reduce visual overhead in production Power BI reports."*
3. **Business Insights from Page 1:** *"Using the South / Electronics snapshot in `Retail_Executive_Scorecard_Dashboard.pdf` ($3.74M revenue, $653.98K profit, 17.48% margin), draft 3 executive takeaways comparing Cameras, Video Equipment, and supplier margins."*
4. **30-Second Portfolio Pitch:** *"Write a tight 30-second recruiter pitch for this 3-page Retail Scorecard covering star-schema design, dynamic metric switching, and quarterly executive KPIs."*

"use client";

type ReportItem = {
  id: string;
  title: string;
  status: "Measured";
  date: string;
  imageUrl?: string | null;
  areaCm2?: number | null;
};

type PreviousReportsProps = {
  reports: ReportItem[];
};

export default function PreviousReports({ reports }: PreviousReportsProps) {
  return (
    <div className="card stack">
      <h2>Previous reports</h2>

      {!reports.length ? (
        <div className="help">No previous reports yet.</div>
      ) : (
        <div className="reportsList">
          {reports.map((report) => (
            <div key={report.id} className="reportCard">
              <div className="reportThumbWrap">
                {report.imageUrl ? (
                  <img
                    src={report.imageUrl}
                    alt={report.title}
                    className="reportThumb"
                  />
                ) : (
                  <div className="reportThumbPlaceholder">No image</div>
                )}
              </div>

              <div className="reportBody">
                <div className="reportTopRow">
                  <div className="reportTitle">{report.title}</div>
                  <span className="badge">{report.status}</span>
                </div>

                <div className="small muted">Date: {report.date}</div>

                {report.areaCm2 !== null && report.areaCm2 !== undefined ? (
                  <div className="small">
                    Measured area: <strong>{report.areaCm2.toFixed(1)} cm²</strong>
                  </div>
                ) : null}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
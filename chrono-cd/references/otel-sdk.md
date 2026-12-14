# Send OTLP metrics and logs with an OpenTelemetry SDK

Prefer OTLP for new services. One SDK setup can export both metrics and logs.
Keep Prometheus scraping for dashboards and alert rules that depend on scraped
series. Check the owner's grant and enable `"otlp": {}` on each service.
Only service replicas receive this configuration. Jobs get no OTLP.

## Keep the injected environment

- Use `OTEL_EXPORTER_OTLP_ENDPOINT` and `OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf` as supplied. Never hard-code endpoints, credentials or headers. Use platform injection or app secrets for confidential configuration.
- Preserve `OTEL_SERVICE_NAME` and the SDK's detected resource. `OTEL_RESOURCE_ATTRIBUTES` contains `k8s.pod.uid`. Replacing the resource or losing that UID causes records to be dropped.
- Leave namespace, pod, container and cluster attribution to the collector. It strips values supplied by the application.
- Keep `OTEL_METRICS_EXPORTER=otlp`, `OTEL_LOGS_EXPORTER=otlp` and `OTEL_EXPORTER_OTLP_METRICS_TEMPORALITY_PREFERENCE=cumulative`.
- Keep `OTEL_TRACES_EXPORTER=none`. Traces are a grant-only pilot. Only use them if the platform enables the exporter and injects a trace endpoint for this service.

Use the [OTLP exporter settings](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/)
and [SDK configuration](https://opentelemetry.io/docs/languages/sdk-configuration/general/).
Lock the package versions in the application's build. Pick one setup per process.

## Node.js

Start with [Node.js auto-instrumentation](https://opentelemetry.io/docs/zero-code/js/).
Use compatible current stable releases of `@opentelemetry/api`,
`@opentelemetry/auto-instrumentations-node` and `pino`. Preload before application
modules so the Pino instrumentation can forward logs. Use a supported Pino version.

```sh
node --require @opentelemetry/auto-instrumentations-node/register server.cjs
```

```js
const { metrics } = require('@opentelemetry/api')
const logger = require('pino')()
const starts = metrics.getMeter('example').createCounter('app.starts')
starts.add(1)
logger.info('service started')
```

## Python

Use the [Python agent](https://opentelemetry.io/docs/zero-code/python/) with
compatible current stable `opentelemetry-distro`, `opentelemetry-exporter-otlp`
and `opentelemetry-instrumentation-logging` packages. Run bootstrap in the
build environment after installing the application's dependencies. Lock the
result before building the runtime image. Enable the logging bridge once.

```sh
opentelemetry-bootstrap -a install
OTEL_PYTHON_LOGGING_AUTO_INSTRUMENTATION_ENABLED=true opentelemetry-instrument python app.py
```

```python
import logging
from opentelemetry import metrics

starts = metrics.get_meter("example").create_counter("app.starts")
starts.add(1)
logging.getLogger("example").warning("service started")
```

## .NET

Install a pinned current stable [OpenTelemetry .NET automatic instrumentation](https://opentelemetry.io/docs/zero-code/dotnet/)
distribution for the container runtime. Load its official startup script in
the app entrypoint before starting the process. Use `ILogger` from
`Microsoft.Extensions.Logging` and add the custom meter to the agent's
subscription. This example assumes an ASP.NET Core application named App.

```sh
. "$OTEL_DOTNET_AUTO_HOME/instrument.sh"
export OTEL_DOTNET_AUTO_METRICS_ADDITIONAL_SOURCES=Example
exec dotnet App.dll
```

```csharp
using System.Diagnostics.Metrics;
using Microsoft.Extensions.Logging;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();
using var meter = new Meter("Example");
meter.CreateCounter<long>("app.starts").Add(1);
app.Logger.LogInformation("service started");
app.Run();
```

## Go

Use the [Go SDK](https://opentelemetry.io/docs/languages/go/instrumentation/)
and its [HTTP exporters](https://opentelemetry.io/docs/languages/go/exporters/).
Lock compatible current stable versions of the imported modules. Go requires
explicit providers. Use the environment-aware default resource for both.
Call this setup once and call the returned shutdown function with a fresh,
bounded context after draining requests.

```go
package instrumentation

import (
    "context"
    "errors"
    "log/slog"

    "go.opentelemetry.io/contrib/bridges/otelslog"
    "go.opentelemetry.io/otel"
    "go.opentelemetry.io/otel/exporters/otlp/otlplog/otlploghttp"
    "go.opentelemetry.io/otel/exporters/otlp/otlpmetric/otlpmetrichttp"
    sdklog "go.opentelemetry.io/otel/sdk/log"
    "go.opentelemetry.io/otel/sdk/metric"
    "go.opentelemetry.io/otel/sdk/resource"
)

func Start(ctx context.Context) (func(context.Context) error, error) {
    m, err := otlpmetrichttp.New(ctx)
    if err != nil {
        return nil, err
    }
    l, err := otlploghttp.New(ctx)
    if err != nil {
        return nil, errors.Join(err, m.Shutdown(ctx))
    }
    r := resource.Default()
    mp := metric.NewMeterProvider(metric.WithResource(r),
        metric.WithReader(metric.NewPeriodicReader(m)))
    lp := sdklog.NewLoggerProvider(sdklog.WithResource(r),
        sdklog.WithProcessor(sdklog.NewBatchProcessor(l)))
    stop := func(ctx context.Context) error {
        return errors.Join(mp.Shutdown(ctx), lp.Shutdown(ctx))
    }
    starts, err := mp.Meter("example").Int64Counter("app.starts")
    if err != nil {
        return nil, errors.Join(err, stop(ctx))
    }
    otel.SetMeterProvider(mp)
    starts.Add(ctx, 1)
    slog.SetDefault(otelslog.NewLogger("example", otelslog.WithLoggerProvider(lp)))
    slog.InfoContext(ctx, "service started")
    return stop, nil
}
```

## Rust

Use [Rust SDK instrumentation](https://opentelemetry.io/docs/languages/rust/instrumentation/)
and [OTLP exporters](https://opentelemetry.io/docs/languages/rust/exporters/).
Pin all OpenTelemetry crates to one release. The Rust OTLP traces exporter
is beta. This example creates only metric and log exporters.

```toml
[dependencies]
opentelemetry = { version = "=0.31.0", features = ["metrics", "logs"] }
opentelemetry_sdk = { version = "=0.31.0", features = ["metrics", "logs"] }
opentelemetry-otlp = { version = "=0.31.0", features = ["http-proto", "metrics", "logs"] }
opentelemetry-appender-tracing = "=0.31.0"
tracing = "0.1"
tracing-subscriber = "0.3"
```

Call once at startup, retain both providers and call `shutdown()` on each
when the service stops. The SDK builders retain resource detection.

```rust
use opentelemetry::metrics::MeterProvider;
use opentelemetry_appender_tracing::layer::OpenTelemetryTracingBridge;
use opentelemetry_otlp::{LogExporter, MetricExporter, Protocol, WithExportConfig};
use opentelemetry_sdk::{logs::SdkLoggerProvider, metrics::SdkMeterProvider};
use tracing_subscriber::prelude::*;

fn start() -> Result<(SdkMeterProvider, SdkLoggerProvider), Box<dyn std::error::Error>> {
    let m = MetricExporter::builder().with_http()
        .with_protocol(Protocol::HttpBinary).build()?;
    let l = LogExporter::builder().with_http()
        .with_protocol(Protocol::HttpBinary).build()?;
    let mp = SdkMeterProvider::builder().with_periodic_exporter(m).build();
    let lp = SdkLoggerProvider::builder().with_batch_exporter(l).build();
    tracing_subscriber::registry().with(OpenTelemetryTracingBridge::new(&lp)).try_init()?;
    mp.meter("example").u64_counter("app.starts").build().add(1, &[]);
    tracing::info!("service started");
    Ok((mp, lp))
}
```

## Before rollout

- Start with [automatic instrumentation](https://opentelemetry.io/docs/zero-code/) where available. Add custom metrics for gaps and manual spans only for a granted trace service.
- Follow [semantic conventions](https://opentelemetry.io/docs/specs/semconv/) and keep metric dimensions low-cardinality. Avoid user IDs and URLs containing IDs.
- Use the [appropriate signal](https://opentelemetry.io/docs/concepts/signals/) for each event or measurement. Keep log records and metrics out of span attributes.
- [Exclude sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/) from attributes and log fields, including Authorization headers, cookies, token-bearing query strings, request bodies and PII.
- On SIGTERM, drain work and allow [SDK shutdown](https://opentelemetry.io/docs/specs/otel/metrics/sdk/#shutdown) to flush the last batch before exit.

## Verify both signals

Wait at least one export interval with the service running. Replace PROJECT,
APP and SERVICE. For an organization, append `&org_id=ORG_UUID` inside each
quoted path. Use the same scope that owns the deployed app.

```sh
nyxid proxy request chrono-cd 'api/v1/projects/PROJECT/apps/APP/telemetry/metrics?service=SERVICE&query=%7B%22chrono.source%22%3D%22otlp%22%7D' --output json
nyxid proxy request chrono-cd 'api/v1/projects/PROJECT/apps/APP/telemetry/logs?service=SERVICE&query=chrono.source%3A%3Dotlp' --output json
```

The first query selects `{"chrono.source"="otlp"}` series. Look for your
counter and fresh samples. The second uses `chrono.source:=otlp`. Look for
the startup message. Empty results warrant checking the grant, rollout,
resource detection and logging bridge before changing collector settings.

using System.Diagnostics;
using System.Security.Cryptography;
using System.Text;
using Serilog.Context;

namespace CatalogoGalacticoWebApi.Middleware;

public class ContextoPeticionMiddleware
{
    private const string CabeceraCorrelacion = "X-Correlation-Id";
    private readonly RequestDelegate _siguiente;
    private readonly ILogger<ContextoPeticionMiddleware> _logger;

    public ContextoPeticionMiddleware(RequestDelegate siguiente, ILogger<ContextoPeticionMiddleware> logger)
    {
        _siguiente = siguiente;
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext contexto)
    {
        var correlationId = Guid.NewGuid().ToString("N")[..8];
        contexto.Items["CorrelationId"] = correlationId;
        contexto.Response.OnStarting(() => { contexto.Response.Headers[CabeceraCorrelacion] = correlationId; return Task.CompletedTask; });

        var ip = contexto.Connection.RemoteIpAddress?.ToString() ?? "desconocido";
        var agente = new string(contexto.Request.Headers.UserAgent.ToString().Where(c => !char.IsControl(c)).ToArray());
        if (agente.Length > 200)
        {
            agente = agente[..200];
        }
        var huella = CalcularHuella(ip, agente);

        using (LogContext.PushProperty("CorrelationId", correlationId))
        using (LogContext.PushProperty("ClientIp", ip))
        using (LogContext.PushProperty("UserAgent", agente))
        using (LogContext.PushProperty("Huella", huella))
        {
            var reloj = Stopwatch.StartNew();
            try
            {
                await _siguiente(contexto);
            }
            finally
            {
                reloj.Stop();
                var usuario = contexto.User.FindFirst("sub")?.Value ?? "anonimo";

                _logger.Log(contexto.Response.StatusCode == 403 ? LogLevel.Warning : LogLevel.Information,
                    "{Metodo} {Ruta} respondió {Estado} en {DuracionMs} ms (usuario {UsuarioId})",
                    contexto.Request.Method,
                    contexto.Request.Path.Value,
                    contexto.Response.StatusCode,
                    reloj.ElapsedMilliseconds,
                    usuario);
            }
        }
    }

    private static string CalcularHuella(string ip, string agente)
    {
        var bytes = SHA256.HashData(Encoding.UTF8.GetBytes($"{ip}|{agente}"));
        return Convert.ToHexString(bytes)[..12].ToLowerInvariant();
    }
}
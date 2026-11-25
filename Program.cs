using CatalogoGalacticoWebApi.Middleware;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.RateLimiting;
using Microsoft.IdentityModel.Tokens;
using Microsoft.OpenApi;
using Serilog;
using System.Text;
using System.Threading.RateLimiting;
using CatalogoGalacticoWebApi.Data;
using CatalogoGalacticoWebApi.Models;
using CatalogoGalacticoWebApi.Services;
using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);
builder.Host.UseSerilog((contexto, config) => config.ReadFrom.Configuration(contexto.Configuration).Enrich.FromLogContext());
var conexion = builder.Configuration.GetConnectionString("DefaultConnection") ??
               throw new InvalidOperationException("Configure ConnectionStrings:DefaultConnection con dotnet user-secrets.");

// La versión explícita evita que las herramientas de EF necesiten abrir una conexión
// solo para descubrir la versión del servidor durante el diseño de migraciones.
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseMySql(conexion, new MySqlServerVersion(new Version(8, 4, 9))));
builder.Services.AddControllers();
builder.Services.AddOpenApi(options =>
{
options.AddOperationTransformer((operation, context, ct) =>
{
    if (!context.Description.ActionDescriptor.EndpointMetadata.OfType<Microsoft.AspNetCore.Authorization.IAllowAnonymous>().Any())
        operation.Security = [new OpenApiSecurityRequirement { [new OpenApiSecuritySchemeReference("Bearer", context.Document)] = [] }];
    return Task.CompletedTask;
});
options.AddDocumentTransformer((document, context, ct) =>
{
    var components = document.Components ??= new OpenApiComponents();
    var schemes = components.SecuritySchemes ??= new Dictionary<string, IOpenApiSecurityScheme>();
    schemes["Bearer"] = new OpenApiSecurityScheme { Type = SecuritySchemeType.Http, Scheme = "bearer", BearerFormat = "JWT" };
    return Task.CompletedTask;
});
});
builder.Services.AddScoped<AuthService>();
var jwtClave = builder.Configuration["Jwt:Clave"] ?? throw new InvalidOperationException("Configure Jwt:Clave en user-secrets.");
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme).AddJwtBearer(options =>
{
    options.MapInboundClaims = false;
    options.TokenValidationParameters = new TokenValidationParameters
    {
        ValidateIssuer = true, ValidIssuer = builder.Configuration["Jwt:Emisor"],
        ValidateAudience = true, ValidAudience = builder.Configuration["Jwt:Audiencia"],
        ValidateIssuerSigningKey = true, IssuerSigningKey = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(jwtClave)),
        ValidateLifetime = true, ClockSkew = TimeSpan.Zero, NameClaimType = "name"
    };
});
builder.Services.AddAuthorization();
builder.Services.AddProblemDetails();
builder.Services.AddExceptionHandler<ManejadorGlobalExcepciones>();
builder.Services.AddRateLimiter(options =>
{
    options.RejectionStatusCode = 429;
    options.AddPolicy("login", context => RateLimitPartition.GetFixedWindowLimiter(
        context.Connection.RemoteIpAddress?.ToString() ?? "desconocido",
        _ => new FixedWindowRateLimiterOptions { PermitLimit = 5, Window = TimeSpan.FromMinutes(1), QueueLimit = 0 }));
});
builder.Services.AddScoped<ICatalogoService, CatalogoService>();
builder.Services.AddScoped<ISimulacionService, SimulacionService>();
builder.Services.AddScoped<IUsuarioService, UsuarioService>();
builder.Services.AddScoped<IPasswordHasher<Usuario>, PasswordHasher<Usuario>>();
builder.Services.AddSingleton<ICifradoService, CifradoService>();

var app = builder.Build();
app.UseMiddleware<ContextoPeticionMiddleware>();
app.UseExceptionHandler();
if (app.Environment.IsDevelopment())
{
    app.MapOpenApi();
    app.UseSwaggerUI(c => c.SwaggerEndpoint("/openapi/v1.json", "Catálogo Galáctico"));
}
app.UseRateLimiter();
app.UseAuthentication();
app.UseAuthorization();
app.MapControllers();
app.Run();

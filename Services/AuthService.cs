using System.IdentityModel.Tokens.Jwt;
using System.Security.Claims;
using System.Text;
using CatalogoGalacticoWebApi.Data;
using CatalogoGalacticoWebApi.Models;
using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;
using Microsoft.IdentityModel.Tokens;

namespace CatalogoGalacticoWebApi.Services;

public class AuthService(AppDbContext db, IPasswordHasher<Usuario> hasher,
    ICifradoService cifrado, IConfiguration config, ILogger<AuthService> logger)
{
    private static readonly Lazy<string> HashFicticio = new(() => new PasswordHasher<Usuario>().HashPassword(new Usuario(), Guid.NewGuid().ToString()));
    public async Task<object?> Login(string correo, string contrasena)
    {
        var huella = cifrado.HuellaCorreo(correo);
        var usuario = await db.Usuarios.FirstOrDefaultAsync(u => u.CorreoBusquedaHash == huella);
        var resultado = hasher.VerifyHashedPassword(usuario ?? new Usuario(), usuario?.PasswordHash ?? HashFicticio.Value, contrasena);
        if (usuario is null || resultado == PasswordVerificationResult.Failed)
        {
            logger.LogWarning("Login incorrecto: credenciales inválidas");
            return null;
        }
        if (resultado == PasswordVerificationResult.SuccessRehashNeeded)
        {
            usuario.PasswordHash = hasher.HashPassword(usuario, contrasena);
            await db.SaveChangesAsync();
        }
        var expira = DateTime.UtcNow.AddMinutes(config.GetValue<int>("Jwt:MinutosExpiracion", 30));
        var token = new JwtSecurityToken(
            issuer: config["Jwt:Emisor"], audience: config["Jwt:Audiencia"],
            claims: [new Claim("sub", usuario.Id.ToString()), new Claim("name", usuario.Nombre), new Claim("role", usuario.Rol)],
            expires: expira,
            signingCredentials: new SigningCredentials(new SymmetricSecurityKey(
                Encoding.UTF8.GetBytes(config["Jwt:Clave"]!)), SecurityAlgorithms.HmacSha256));
        logger.LogInformation("Login correcto para el usuario {UsuarioId}", usuario.Id);
        return new { token = new JwtSecurityTokenHandler().WriteToken(token), expira, nombre = usuario.Nombre, rol = usuario.Rol };
    }
}

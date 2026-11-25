using System.ComponentModel.DataAnnotations;
using CatalogoGalacticoWebApi.Services;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.RateLimiting;

namespace CatalogoGalacticoWebApi.Controllers;

public record LoginInput([Required, EmailAddress] string Correo, [Required] string Contrasena);

[Route("api/auth")]
public class AuthController(AuthService auth) : ApiControllerBase
{
    [HttpPost("login"), AllowAnonymous, EnableRateLimiting("login")]
    public async Task<IActionResult> Login(LoginInput input)
    {
        var respuesta = await auth.Login(input.Correo, input.Contrasena);
        return respuesta is null ? Unauthorized(new { mensaje = "Correo o contraseña incorrectos" }) : Ok(respuesta);
    }

    [HttpGet("yo")]
    public IActionResult Yo() => Ok(new { id = User.FindFirst("sub")?.Value, nombre = User.Identity?.Name });
}

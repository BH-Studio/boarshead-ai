// One triangle or quad per draw, in clip space. SDL GPU reserves space1
// for DXIL vertex uniforms. Each field occupies a whole 16-byte slot.
cbuffer Draw : register(b0, space1)
{
    float4 corners[4];
    float4 tint;
};

struct Raster
{
    float4 position : SV_Position;
    float4 color : TEXCOORD0;
};

Raster vsMain(uint vertex : SV_VertexID)
{
    static const uint order[6] = {0, 1, 2, 0, 2, 3};
    Raster v;
    v.position = corners[order[vertex]];
    v.color = tint;
    return v;
}

float4 psMain(Raster v) : SV_Target0
{
    return v.color;
}

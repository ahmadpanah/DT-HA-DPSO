// ns-3 template: profile the 3D urban channel (Sec. II-B, Eq. 7).
//
// Build: copy into ns-3 scratch/ and run:
//   ./ns3 run "scratch/channel_profile --nUe=250 --nUav=4 --out=channel_profile.json"
//
// This template only sketches the measurement; fill in the ns-3 propagation
// model calls (ThreeGppUmi, etc.) and write the JSON consumed by
// sim/ns3/parse_ns3.py.

#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/mobility-module.h"

#include <fstream>
#include <iostream>

using namespace ns3;

int main(int argc, char *argv[])
{
    uint32_t nUe = 250, nUav = 4;
    std::string out = "channel_profile.json";

    CommandLine cmd;
    cmd.AddValue("nUe", "number of UEs", nUe);
    cmd.AddValue("nUav", "number of UAVs", nUav);
    cmd.AddValue("out", "output JSON path", out);
    cmd.Parse(argc, argv);

    // TODO: build ns-3 nodes, mobility, and a propagation loss model.
    // TODO: measure path loss / LoS probability / shadowing std.
    // TODO: write JSON in the schema of sim/README.md.

    std::ofstream f(out);
    f << "{\n";
    f << "  \"n_ue\": " << nUe << ",\n";
    f << "  \"n_uav\": " << nUav << ",\n";
    f << "  \"shadowing_std_db_los\": 5.8,\n";
    f << "  \"shadowing_std_db_nlos\": 8.7,\n";
    f << "  \"path_loss_at_1km_db_los\": 120.0,\n";
    f << "  \"path_loss_at_1km_db_nlos\": 135.0\n";
    f << "}\n";
    f.close();

    std::cout << "wrote " << out << std::endl;
    return 0;
}
